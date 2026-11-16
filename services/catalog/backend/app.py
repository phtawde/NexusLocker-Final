from flask import Flask
from backend.routes.products_route import products_bp

app = Flask(__name__)

app.register_blueprint(products_bp)