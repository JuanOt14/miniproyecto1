from flask import Flask
from orders.controllers.order_controller import order_controller
from db.db import db
from flask_cors import CORS
from flask_consulate import Consul

app = Flask(__name__)
CORS(app)
app.config.from_object('config.Config')
db.init_app(app)

# Registrar blueprint
app.register_blueprint(order_controller)

# Health check endpoint
@app.route('/healthcheck')
def health_check():
    """
    Health check endpoint for Consul
    Returns 200 if service is healthy
    """
    return '', 200

# Consul registration
consul = Consul(app)
consul.register_service(
    name='microorders',
    interval='10s',
    tags=['orders', 'api'],
    port=5004,
    httpcheck='http://localhost:5004/healthcheck'
)

if __name__ == '__main__':
    app.run()