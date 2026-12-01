# File: test_order_routes.py
# Description: Exercise cart, checkout, and order HTTP routes.
# Author: NexusLocker project team (individual author unlisted)

import importlib.util
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/orders'))
from backend.services import checkout_service as service
from backend.repositories import cart_repo, order_repo
from backend.errors import CatalogRequestError, CatalogUnavailableError

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
catalogErrors=load('catalog_test_errors',ROOT/'services/catalog/backend/errors.py')
catalogPath=None
def catalogDb():
 db=sqlite3.connect(catalogPath);db.execute('PRAGMA foreign_keys=ON');return db
with patch.dict(sys.modules,{'backend.errors':catalogErrors}),patch('backend.repositories.db.get_db',catalogDb):
 catalog=load('catalog_test_repo',ROOT/'services/catalog/backend/repositories/reservation_repo.py')

class CheckoutTests(unittest.TestCase):
 def setUp(self):
  global catalogPath
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  os.environ['DATABASE_PATH']=str(Path(self.tmp.name)/'orders.db')
  catalogPath=str(Path(self.tmp.name)/'catalog.db')
  for path,schema in [(os.environ['DATABASE_PATH'],ROOT/'services/orders/database/schema.sql'),(catalogPath,ROOT/'services/catalog/database/schema.sql')]:
   with sqlite3.connect(path) as db:db.executescript(schema.read_text())
  with catalogDb() as db:
   db.executemany('INSERT INTO products(product_id,name,price_cents,stock) VALUES (?,?,?,?)',[(1,'Mouse',1234,10),(2,'Keyboard',5000,10)])
  self.email='shopper@example.test';self.key=str(uuid4())
  def translate(fn,*args):
   try:return fn(*args)
   except catalogErrors.ProductNotFoundError as e:raise CatalogRequestError(str(e),404)
   except catalogErrors.ReservationNotFoundError as e:raise CatalogRequestError(str(e),404)
   except (catalogErrors.ReservationConflictError,catalogErrors.InsufficientStockError) as e:raise CatalogRequestError(str(e),409)
  def product(pid):
   with catalogDb() as db:r=db.execute('SELECT stock FROM products WHERE product_id=?',(pid,)).fetchone()
   if r is None:raise CatalogRequestError('Missing product',404)
   return {'id':pid,'stock':r[0]}
  self.commit=lambda key:translate(catalog.changeStatus,key,'commit')
  for name,fn in dict(getProduct=product,reserveInventory=lambda key,items:translate(catalog.reserve,key,items),commitReservation=self.commit).items():
   p=patch.object(service,name,side_effect=fn);p.start();self.addCleanup(p.stop)
 def add(self,qty=2):service.addToCart({'id':1},qty,self.email)
 def count(self,table):
  with sqlite3.connect(os.environ['DATABASE_PATH']) as db:return db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
 def stock(self):
  with catalogDb() as db:return db.execute('SELECT stock FROM products WHERE product_id=1').fetchone()[0]
 def test_product_object(self):
  class Product:
   def getId(self):return 1
  service.addToCart(Product(),2,self.email)
  self.assertEqual(cart_repo.getByEmail(self.email).getCartItems()[0].getQuantity(),2)
 def test_repeated_checkout_skips_stock_validation(self):
  self.add(10);r=service.checkout(self.email,self.key)
  self.assertEqual(self.stock(),0)
  with patch.object(service,'getProduct',side_effect=AssertionError('Should reuse checkout')):
   self.assertEqual(service.checkout(self.email,self.key),r)
 def test_checkout_leaves_stock_validation_to_reservations(self):
  self.add()
  with patch.object(service,'getProduct',side_effect=AssertionError('Checkout should reserve directly')):
   self.assertEqual(service.checkout(self.email,self.key)['status'],'completed')
 def test_expiration_during_commit(self):
  self.add()
  def expireThenCommit(key):
   with catalogDb() as db:db.execute("UPDATE reservations SET expires_at='2000-01-01 00:00:00'")
   return self.commit(key)
  with patch.object(service,'commitReservation',side_effect=expireThenCommit):r=service.checkout(self.email,self.key)
  self.assertEqual(r['status'],'failed');self.assertEqual(self.stock(),10)
  self.assertEqual(order_repo.getById(r['order_id']).getOrderStatus(),'cancelled')
  self.assertEqual(len(cart_repo.getByEmail(self.email).getCartItems()),1)
 def test_cart_merge(self):
  self.add();self.add(3);items=cart_repo.getByEmail(self.email).getCartItems();self.assertEqual(len(items),1);self.assertEqual(items[0].getQuantity(),5)
 def test_invalid_amount_and_combined_stock(self):
  for amount in [0,-1,True,1.5]:
   with self.assertRaises(ValueError):self.add(amount)
  self.add(8)
  with self.assertRaises(ValueError):self.add(3)
  self.assertEqual(cart_repo.getByEmail(self.email).getCartItems()[0].getQuantity(),8)
 def test_missing_product(self):
  with self.assertRaises(CatalogRequestError):service.addToCart({'id':999},1,self.email)
  self.assertEqual(cart_repo.getByEmail(self.email).getCartItems(),[])
 def test_checkout_snapshot_replay(self):
  self.add();r=service.checkout(self.email,self.key);self.assertEqual(r['status'],'completed');self.assertEqual(self.stock(),8)
  order=order_repo.getById(r['order_id']);self.assertEqual(order.getSubtotal(),24.68);self.assertEqual(len(order.getOrderItems()),1)
  self.assertEqual(cart_repo.getByEmail(self.email).getCartItems(),[])
  self.assertEqual(service.checkout(self.email,self.key),r);self.assertEqual(self.count('orders'),1);self.assertEqual(self.stock(),8)
 def test_reservation_timeout_retry(self):
  self.add();original=service.reserveInventory.side_effect
  def timeout(*args):original(*args);raise CatalogUnavailableError('Unknown outcome')
  with patch.object(service,'reserveInventory',side_effect=timeout):r=service.checkout(self.email,self.key)
  self.assertEqual(r['status'],'pending');self.assertEqual(self.stock(),8)
  done=service.recoverCheckout(r['checkout_id']);self.assertEqual(done['status'],'completed');self.assertEqual(self.stock(),8)
 def test_commit_timeout_after_success(self):
  self.add()
  def timeout(key):self.commit(key);raise CatalogUnavailableError('Unknown outcome')
  with patch.object(service,'commitReservation',side_effect=timeout):r=service.checkout(self.email,self.key)
  self.assertEqual(r['status'],'pending');self.assertEqual(self.count('orders'),0)
  done=service.recoverCheckout(r['checkout_id']);self.assertEqual(done['status'],'completed');self.assertEqual(self.count('orders'),1);self.assertEqual(self.stock(),8)
 def test_cart_preserved_when_edited(self):
  self.add()
  with patch.object(service,'reserveInventory',side_effect=CatalogUnavailableError('Down')):r=service.checkout(self.email,self.key)
  service.addToCart({'id':2},1,self.email)
  service.recoverCheckout(r['checkout_id']);self.assertEqual(len(cart_repo.getByEmail(self.email).getCartItems()),2)
 def test_stock_lost_between_cart_and_checkout(self):
  self.add()
  with catalogDb() as db:db.execute('UPDATE products SET stock=0 WHERE product_id=1')
  r=service.checkout(self.email,self.key);self.assertEqual(r['status'],'failed');self.assertEqual(self.count('orders'),0);self.assertEqual(len(cart_repo.getByEmail(self.email).getCartItems()),1)
 def test_expired_hold(self):
  self.add();original=service.reserveInventory.side_effect
  def timeout(*args):original(*args);raise CatalogUnavailableError('Unknown outcome')
  with patch.object(service,'reserveInventory',side_effect=timeout):r=service.checkout(self.email,self.key)
  with catalogDb() as db:db.execute("UPDATE reservations SET expires_at='2000-01-01 00:00:00'")
  r=service.recoverCheckout(r['checkout_id']);self.assertEqual(r['status'],'failed');self.assertEqual(self.stock(),10)
 def test_ownership(self):
  self.add();r=service.checkout(self.email,self.key);self.assertIsNone(service.getCheckout(r['checkout_id'],'other@example.test'))
 def test_stale_cart_cannot_overwrite(self):
  self.add();old=cart_repo.getByEmail(self.email);self.add(1)
  with self.assertRaises(ValueError):cart_repo.updateCart(old.getId(),old)
 def test_two_recovery_calls(self):
  self.add();r=order_repo.createOrGetCheckout(self.email,self.key);results=[];errors=[]
  def run():
   try:results.append(service.recoverCheckout(r['checkout_id']))
   except Exception as e:errors.append(e)
  ts=[threading.Thread(target=run) for _ in range(2)]
  for t in ts:t.start()
  for t in ts:t.join()
  self.assertEqual(errors,[]);self.assertEqual(len(results),2);self.assertEqual(self.count('orders'),1);self.assertEqual(self.stock(),8)
 def test_new_key_during_pending_rejected(self):
  self.add();order_repo.createOrGetCheckout(self.email,self.key)
  with self.assertRaises(ValueError):order_repo.createOrGetCheckout(self.email,str(uuid4()))
 def test_empty_cart(self):
  cart_repo.initializeCart(self.email)
  with self.assertRaises(ValueError):service.checkout(self.email,self.key)


from backend.app import app
from backend.errors import AccountsUnavailableError

class RouteTests(unittest.TestCase):
 def setUp(self):
  CheckoutTests.setUp(self)
  app.config.update(TESTING=True,CSRF_TRUSTED_ORIGINS={'http://localhost:5173'})
  self.client=app.test_client();self.client.set_cookie('sessionId','test-session')
  self.origin={'Origin':'http://localhost:5173'}
  auth=patch('backend.app.getCurrentUser',return_value={'email':self.email})
  self.auth=auth.start();self.addCleanup(auth.stop)
 add=CheckoutTests.add
 count=CheckoutTests.count
 stock=CheckoutTests.stock
 def test_app_imports_and_routes_exist(self):
  paths={rule.rule for rule in app.url_map.iter_rules()}
  self.assertTrue({'/api/cart','/api/cart/items','/api/checkout','/api/orders'}<=paths)
 def test_authentication_required(self):
  self.auth.return_value=None
  self.assertEqual(self.client.get('/api/cart').status_code,401)
  self.assertEqual(self.client.get('/api/orders').status_code,401)
  self.assertEqual(self.client.post('/api/checkout',headers=self.origin).status_code,401)
 def test_origin_required(self):
  for headers in [{},{'Origin':'https://untrusted.test'}]:
   self.assertEqual(self.client.post('/api/cart/items',json={'product_id':1},headers=headers).status_code,403)
 def test_empty_cart_response(self):
  self.assertEqual(self.client.get('/api/cart').get_json(),{'cart_id':None,'cart_items':[]})
 def test_add_and_load_product_details(self):
  r=self.client.post('/api/cart/items',json={'product_id':1,'quantity':2},headers=self.origin)
  self.assertEqual(r.status_code,201)
  item=self.client.get('/api/cart').get_json()['cart_items'][0]
  self.assertEqual(item['product_id'],1);self.assertEqual(item['quantity'],2);self.assertEqual(item['product']['id'],1)
 def test_add_ignores_browser_identity(self):
  r=self.client.post('/api/cart/items',json={'product_id':1,'email':'victim@example.test'},headers=self.origin)
  self.assertEqual(r.status_code,201);self.assertIsNone(cart_repo.getByEmail('victim@example.test'))
 def test_invalid_json(self):
  self.assertEqual(self.client.post('/api/cart/items',json=[],headers=self.origin).status_code,400)
 def test_invalid_quantity(self):
  for q in [0,-1,True,1.5,'2']:
   self.assertEqual(self.client.post('/api/cart/items',json={'product_id':1,'quantity':q},headers=self.origin).status_code,400)
 def test_patch_sets_quantity(self):
  self.add()
  r=self.client.patch('/api/cart/items/1',json={'quantity':5},headers=self.origin)
  self.assertEqual(r.status_code,200)
  self.assertEqual(cart_repo.getByEmail(self.email).getCartItems()[0].getQuantity(),5)
 def test_missing_cart_item(self):
  self.assertEqual(self.client.patch('/api/cart/items/1',json={'quantity':1},headers=self.origin).status_code,404)
 def test_delete_last_and_repeat(self):
  self.add()
  for _ in range(2):self.assertEqual(self.client.delete('/api/cart/items/1',headers=self.origin).status_code,200)
  self.assertEqual(self.client.get('/api/cart').get_json()['cart_items'],[])
 def test_removed_catalog_product_remains_visible_in_payload(self):
  self.add()
  with catalogDb() as db:db.execute('DELETE FROM products WHERE product_id=1')
  items=self.client.get('/api/cart').get_json()['cart_items']
  self.assertEqual(len(items),1);self.assertIsNone(items[0]['product'])
 def test_checkout_requires_key(self):
  self.add();self.assertEqual(self.client.post('/api/checkout',headers=self.origin).status_code,400)
 def test_checkout_complete_and_replay(self):
  self.add();headers={**self.origin,'Idempotency-Key':self.key}
  r=self.client.post('/api/checkout',headers=headers);self.assertEqual(r.status_code,200)
  self.assertEqual(r.get_json()['status'],'completed');self.assertEqual(self.stock(),8)
  again=self.client.post('/api/checkout',headers=headers)
  self.assertEqual(again.get_json(),r.get_json());self.assertEqual(self.count('orders'),1)
  self.assertEqual(self.client.get(r.headers['Location']).status_code,200)
 def test_checkout_pending_response(self):
  self.add()
  with patch.object(service,'reserveInventory',side_effect=CatalogUnavailableError('Down')):
   r=self.client.post('/api/checkout',headers={**self.origin,'Idempotency-Key':self.key})
  self.assertEqual(r.status_code,202);self.assertEqual(r.headers['Retry-After'],'1')
  self.assertEqual(self.client.get(r.headers['Location']).get_json()['status'],'pending')
 def test_checkout_failed_response(self):
  self.add()
  with catalogDb() as db:db.execute('UPDATE products SET stock=0 WHERE product_id=1')
  r=self.client.post('/api/checkout',headers={**self.origin,'Idempotency-Key':self.key})
  self.assertEqual(r.status_code,409);self.assertEqual(r.get_json()['status'],'failed')
 def test_checkout_ownership(self):
  self.add();r=service.checkout(self.email,self.key)
  self.auth.return_value={'email':'other@example.test'}
  self.assertEqual(self.client.get('/api/checkout/'+r['checkout_id']).status_code,404)
 def test_order_list_and_details(self):
  self.add();r=service.checkout(self.email,self.key)
  orders=self.client.get('/api/orders').get_json();self.assertEqual(len(orders),1)
  order=self.client.get('/api/orders/'+str(r['order_id'])).get_json()
  self.assertEqual(order['subtotal'],24.68);self.assertEqual(len(order['order_items']),1)
 def test_order_ownership(self):
  self.add();r=service.checkout(self.email,self.key)
  self.auth.return_value={'email':'other@example.test'}
  self.assertEqual(self.client.get('/api/orders/'+str(r['order_id'])).status_code,404)
  self.assertEqual(self.client.get('/api/orders').get_json(),[])
 def test_accounts_unavailable(self):
  self.auth.side_effect=AccountsUnavailableError('Down')
  self.assertEqual(self.client.get('/api/cart').status_code,503)
 def test_sqlite_busy_response(self):
  with patch.object(service,'getCart',side_effect=sqlite3.OperationalError('database is locked')):
   r=self.client.get('/api/cart')
  self.assertEqual(r.status_code,503);self.assertEqual(r.headers['Retry-After'],'1')
 def test_json_404_and_private_cache_headers(self):
  r=self.client.get('/api/unknown');self.assertEqual(r.status_code,404);self.assertIn('error',r.get_json())
  self.assertEqual(self.client.get('/api/cart').headers['Cache-Control'],'no-store')

if __name__ == '__main__':unittest.main(verbosity=2)
