from flask import Flask
from products.controllers.product_controller import product_controller
from db.db import db
from flask_cors import CORS
from flask_consulate import Consul
import os, time
from sqlalchemy.exc import OperationalError
from sqlalchemy import text

app = Flask(__name__)
app.config.from_object("config.Config")
app.secret_key = os.getenv("SECRET_KEY", "secret123")

CORS(
    app,
    supports_credentials=True,
    resources={r"/*": {"origins": ["http://192.168.80.3:5001", "http://localhost:5001"]}},
)

db.init_app(app)
app.register_blueprint(product_controller)

def wait_db():
    with app.app_context():
        for _ in range(30):
            try:
                db.session.execute(text("SELECT 1"))
                return
            except OperationalError:
                time.sleep(1)
        raise RuntimeError("DB not ready")

@app.route("/healthcheck")
def healthcheck():
    return "", 200

with app.app_context():
    wait_db()
    db.create_all()

    # Seed opcional
    from products.models.product_model import Product
    if Product.query.count() == 0:
        db.session.add(Product(name="Arroz", description="1 lb", price=5000, quantity=20))
        db.session.add(Product(name="Cafe", description="250g", price=18000, quantity=10))
        db.session.commit()

consul = Consul(app=app)
service_addr = os.getenv("SERVICE_ADDRESS", "microproducts")
consul.register_service(
    name="microproducts",
    interval="10s",
    tags=["products", "api"],
    port=5003,
    address=service_addr,
    httpcheck=f"http://{service_addr}:5003/healthcheck",
)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)