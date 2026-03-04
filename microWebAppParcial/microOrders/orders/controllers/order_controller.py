import os
from flask import Blueprint, request, jsonify, session
from orders.models.order_model import Order, OrderItem
from db.db import db
import requests
from consul_agent import discover_service_url

order_controller = Blueprint("order_controller", __name__)

def discover_service_url(service_name: str) -> str:
    consul_host = os.getenv("CONSUL_HOST", "consul")
    consul_port = os.getenv("CONSUL_PORT", "8500")
    url = f"http://{consul_host}:{consul_port}/v1/health/service/{service_name}?passing=true"

    try:
        r = requests.get(url, timeout=3)
        r.raise_for_status()
        data = r.json()
    except Exception:
        raise RuntimeError("No se pudo consultar Consul")

    if not data:
        raise RuntimeError(f"Servicio {service_name} no disponible en Consul")

    svc = data[0]["Service"]
    addr = svc.get("Address") or data[0]["Node"].get("Address")
    port = svc.get("Port")
    return f"http://{addr}:{port}"

@order_controller.route("/api/orders", methods=["GET"])
def get_all_orders():
    orders = Order.query.order_by(Order.id.desc()).all()
    return jsonify([o.to_dict() for o in orders]), 200

@order_controller.route("/api/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"message": "Orden no encontrada"}), 404
    return jsonify(order.to_dict()), 200

@order_controller.route("/api/orders", methods=["POST"])
def create_order():
    data = request.get_json() or {}

    user_id = data.get("user_id")

    if not user_id:
        return jsonify({"message": "Información de usuario inválida"}), 400

    # Descubrir servicio de usuarios
    try:
        user_service_url = discover_service_url("microusers")
    except Exception as e:
        return jsonify({"message": str(e)}), 500

    resp = requests.get(f"{user_service_url}/api/users/{user_id}", timeout=5)

    if resp.status_code != 200:
        return jsonify({"message": "Usuario no existe"}), 404

    user_data = resp.json()
    user_name = user_data.get("name")
    user_email = user_data.get("email")

    products = data.get("products")
    if not products or not isinstance(products, list):
        return jsonify({"message": "Falta o es inválida la información de los productos"}), 400

    # Descubrir servicio de productos (SIN hardcode)
    try:
        product_service_url = discover_service_url("microproducts")
    except Exception as e:
        return jsonify({"message": str(e)}), 500

    # 1) Validar todo primero
    fetched = []
    total = 0.0

    for item in products:
        product_id = item.get("id")
        qty = item.get("quantity")

        if product_id is None or qty is None:
            return jsonify({"message": "Bad request"}), 400

        try:
            qty = int(qty)
        except:
            return jsonify({"message": "Bad request"}), 400

        if qty <= 0:
            return jsonify({"message": "Bad request"}), 400

        resp = requests.get(f"{product_service_url}/api/products/{product_id}", timeout=5)

        if resp.status_code == 404:
            return jsonify({"message": "Producto no existe"}), 404

        if resp.status_code != 200:
            return jsonify({"message": "Error interno"}), 500

        p = resp.json()
        available = int(p.get("quantity", p.get("stock", 0)))

        if available < qty:
            return jsonify({"message": "Inventario insuficiente"}), 409

        unit_price = float(p.get("price", 0))
        subtotal = unit_price * qty
        total += subtotal

        fetched.append({
            "product_id": int(p["id"]),
            "product_name": p.get("name"),
            "unit_price": unit_price,
            "qty": qty,
            "new_quantity": available - qty,
            "subtotal": subtotal
        })

    # 2) Actualizar inventario
    for f in fetched:
        upd = requests.put(
            f"{product_service_url}/api/products/{f['product_id']}",
            json={"quantity": f["new_quantity"]},
            timeout=5
        )
        if upd.status_code != 200:
            return jsonify({"message": "Error actualizando inventario"}), 500

    # 3) Guardar orden + items
    order = Order(user_name=user_name, user_email=user_email, total=total)
    db.session.add(order)
    db.session.flush()  # para obtener order.id

    for f in fetched:
        db.session.add(OrderItem(
            order_id=order.id,
            product_id=f["product_id"],
            product_name=f["product_name"],
            unit_price=f["unit_price"],
            quantity=f["qty"],
            subtotal=f["subtotal"],
        ))

    db.session.commit()
    return jsonify({"message": "Orden creada exitosamente", "order": order.to_dict()}), 201