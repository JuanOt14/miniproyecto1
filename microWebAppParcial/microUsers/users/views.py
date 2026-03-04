from flask import Flask
from users.controllers.user_controller import user_controller
from db.db import db
from flask_cors import CORS
from flask_consulate import Consul
import os, time
from sqlalchemy import create_engine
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
app.register_blueprint(user_controller)

def wait_db():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)

    retries = 20
    while retries > 0:
        try:
            connection = engine.connect()
            connection.close()
            print("Database ready!")
            return
        except OperationalError:
            print("Database not ready, waiting...")
            retries -= 1
            time.sleep(3)

    raise RuntimeError("Database not ready after retries")

@app.route("/healthcheck")
def healthcheck():
    return "", 200

with app.app_context():
    wait_db()
    db.create_all()

    # Seed opcional
    from users.models.user_model import Users
    if Users.query.count() == 0:
        db.session.add(Users(name="juan", email="juan@gmail.com", username="juan", password="123"))
        db.session.add(Users(name="maria", email="maria@gmail.com", username="maria", password="456"))
        db.session.commit()

from consul_agent import register_service

# consulate simplified registration
register_service(app, name="microusers", port=5002, tags=["users", "api"])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)