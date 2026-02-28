from flask import Blueprint, request, jsonify, session
from orders.models.order_model import Order
from db.db import db
import requests
import os

order_controller = Blueprint('order_controller', __name__)

@order_controller.route('/api/orders', methods=['GET'])
def get_all_orders():
    orders = Order.query.all()
    return jsonify([o.to_dict() for o in orders]), 200

@order_controller.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get(order_id)

    if not order:
        return jsonify({"message": "Orden no encontrada"}), 404

    return jsonify(order.to_dict()), 200

@order_controller.route('/api/orders', methods=['POST'])
def create_order():

    data = request.get_json()

    user_name = session.get('username')
    user_email = session.get('email')

    if not user_name or not user_email:
        return jsonify({'message': 'Información de usuario inválida'}), 400

    products = data.get('products')
    if not products or not isinstance(products, list):
        return jsonify({'message': 'Falta o es inválida la información de los productos'}), 400

    total = 0

    for item in products:
        product_id = item.get("id")
        quantity = item.get("quantity")

        # 🔹 LLAMAR MICROSERVICIO PRODUCTOS
        product_service_url = os.getenv("PRODUCT_SERVICE_URL")

        response = requests.get(f"{product_service_url}/api/products/{product_id}")

        if response.status_code == 404:
            return jsonify({"message": "Producto no existe"}), 404

        product_data = response.json()

        if product_data["stock"] < quantity:
            return jsonify({"message": "Inventario insuficiente"}), 409

        total += product_data["price"] * quantity

        # 🔹 Actualizar inventario
        update_response = requests.put(
            f"{product_service_url}/api/products/{product_id}",
            json={"stock": product_data["stock"] - quantity}
        )

        if update_response.status_code != 200:
            return jsonify({"message": "Error actualizando inventario"}), 500

    # 🔹 Crear orden
    new_order = Order(
        user_name=user_name,
        user_email=user_email,
        total=total
    )

    db.session.add(new_order)
    db.session.commit()

    return jsonify({"message": "Orden creada exitosamente"}), 201

