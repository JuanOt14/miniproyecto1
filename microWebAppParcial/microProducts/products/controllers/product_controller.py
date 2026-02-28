from flask import Blueprint, request, jsonify
from products.models.product_model import Products
from db.db import db

product_controller = Blueprint('product_controller', __name__)

# GET all
@product_controller.route('/api/products', methods=['GET'])
def get_products():
    products = Products.query.all()
    result = [
        {
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'price': float(p.price),
            'stock': p.stock
        } for p in products
    ]
    return jsonify(result)

# GET one by id
@product_controller.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    p = Products.query.get_or_404(product_id)
    return jsonify({
        'id': p.id,
        'name': p.name,
        'description': p.description,
        'price': float(p.price),
        'stock': p.stock
    })

# POST create
@product_controller.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    new_product = Products(
        name=data['name'],
        description=data.get('description', ''),
        price=data.get('price', 0),
        stock=data.get('stock', 0)
    )

    db.session.add(new_product)
    db.session.commit()

    return jsonify({'message': 'Product created successfully'}), 201

# PUT update
@product_controller.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):

    product = Product.query.get(product_id)

    if not product:
        return jsonify({"message": "Producto no encontrado"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"message": "Datos inválidos"}), 400

    # Actualizar campos si vienen en el JSON
    if "name" in data:
        product.name = data["name"]

    if "price" in data:
        try:
            product.price = float(data["price"])
        except:
            return jsonify({"message": "Precio inválido"}), 400

    if "quantity" in data:
        try:
            new_quantity = int(data["quantity"])
            if new_quantity < 0:
                return jsonify({"message": "El stock no puede ser negativo"}), 400
            product.quantity = new_quantity
        except:
            return jsonify({"message": "Cantidad inválida"}), 400

    try:
        db.session.commit()
        return jsonify({
            "message": "Producto actualizado correctamente",
            "product": {
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": product.quantity
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error interno del servidor"}), 500

# DELETE
@product_controller.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    p = Products.query.get_or_404(product_id)
    db.session.delete(p)
    db.session.commit()
    return jsonify({'message': 'Product deleted successfully'})
