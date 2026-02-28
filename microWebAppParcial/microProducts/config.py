import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "secret123")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:root@products_db:3306/products_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Consul
    CONSUL_HOST = os.getenv("CONSUL_HOST", "consul")
    CONSUL_PORT = int(os.getenv("CONSUL_PORT", "8500"))