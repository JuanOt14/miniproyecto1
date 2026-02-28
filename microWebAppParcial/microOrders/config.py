import os

class Config:
    SECRET_KEY = "supersecret"
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:root@orders_db:3306/orders_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False