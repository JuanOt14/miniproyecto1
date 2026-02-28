from flask import Blueprint, request, jsonify
from products.models.product_model import Product
from db.db import db

product_controller = Blueprint("product_controller", __name__)

@product_controller.route("/api/products", methods=["GET"])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products]), 200

@product_controller.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    p = Product.query.get(product_id)
    if not p:
        return jsonify({"message": "Producto no existe"}), 404
    return jsonify(p.to_dict()), 200

@product_controller.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json() or {}

    if "name" not in data:
        return jsonify({"message": "Falta el nombre"}), 400

    new_product = Product(
        name=data["name"],
        description=data.get("description", ""),
        price=data.get("price", 0),
        quantity=data.get("quantity", 0),
    )

    db.session.add(new_product)
    db.session.commit()
    return jsonify({"message": "Product created successfully", "product": new_product.to_dict()}), 201

@product_controller.route("/api/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"message": "Producto no existe"}), 404

    data = request.get_json() or {}
    if not data:
        return jsonify({"message": "Bad request"}), 400

    if "name" in data:
        product.name = data["name"]

    if "description" in data:
        product.description = data["description"]

    if "price" in data:
        try:
            product.price = float(data["price"])
        except:
            return jsonify({"message": "Precio inválido"}), 400

    # Acepta quantity (frontend) y stock (por compatibilidad)
    if "quantity" in data or "stock" in data:
        raw = data.get("quantity", data.get("stock"))
        try:
            q = int(raw)
            if q < 0:
                return jsonify({"message": "Inventario no puede ser negativo"}), 400
            product.quantity = q
        except:
            return jsonify({"message": "Cantidad inválida"}), 400

    db.session.commit()
    return jsonify({"message": "Producto actualizado", "product": product.to_dict()}), 200

@product_controller.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    p = Product.query.get(product_id)
    if not p:
        return jsonify({"message": "Producto no existe"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "Product deleted successfully"}), 200