from flask import Flask
from backend.routes.checkout_route import checkout_bp
from backend.routes.orders_route import orders_bp

app = Flask(__name__)

app.register_blueprint(checkout_bp)
app.register_blueprint(orders_bp)