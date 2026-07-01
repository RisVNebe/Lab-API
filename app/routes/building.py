from flask import request, jsonify, make_response
from sqlalchemy import func
from app.routes.title import api_bp
from app.extensions import db
from app.models.models import Products, Warehouses, Quiz, Task


def product_to_dict(product, include_warehouse=True):

    data = {
        "productCode": product.productCode,
        "productName": product.productName,
        "productLine": product.productLine,
        "productScale": product.productScale,
        "productVendor": product.productVendor,
        "productDescription": product.productDescription,
        "quantityInStock": product.quantityInStock,
        "warehouseCode": product.warehouseCode,
        "buyPrice": float(product.buyPrice) if product.buyPrice else None,
        "MSRP": float(product.MSRP) if product.MSRP else None
    }
    if include_warehouse and product.warehouses:
        data["warehouse"] = {
            "warehouseCode": product.warehouses.warehouseCode,
            "warehouseName": product.warehouses.warehouseName,
            "warehousePctCap": product.warehouses.warehousePctCap
        }
    return data

def validate_product_data(data, partial=False):

    required = ['productCode', 'productName', 'productLine', 'productVendor',
                'quantityInStock', 'warehouseCode', 'buyPrice', 'MSRP']
    if not partial:
        for field in required:
            if field not in data:
                return False, f"Missing required field: {field}"
    if 'warehouseCode' in data:
        warehouse = Warehouses.query.get(data['warehouseCode'])
        if not warehouse:
            return False, f"Warehouse with code {data['warehouseCode']} not found"
    return True, None

@api_bp.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    if not data:
        return make_response(jsonify({"error": "No input data"}), 400)
    valid, msg = validate_product_data(data, partial=False)
    if not valid:
        return make_response(jsonify({"error": msg}), 400)
    if Products.query.get(data['productCode']):
        return make_response(jsonify({"error": "Product already exists"}), 409)
    product = Products(
        productCode=data['productCode'],
        productName=data['productName'],
        productLine=data['productLine'],
        productScale=data.get('productScale', ''),
        productVendor=data['productVendor'],
        productDescription=data.get('productDescription', ''),
        quantityInStock=data['quantityInStock'],
        warehouseCode=data['warehouseCode'],
        buyPrice=data['buyPrice'],
        MSRP=data['MSRP']
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product_to_dict(product)), 201

@api_bp.route('/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    pagination = Products.query.paginate(page=page, per_page=per_page, error_out=True)
    products = db.session.query(Products).all()
    
    return jsonify([product_to_dict(p, include_warehouse=True) for p in products])

@api_bp.route('/products/<string:product_code>', methods=['GET'])
def get_product(product_code):
    product = Products.query.get(product_code)
    if not product:
        return make_response(jsonify({"error": "Product not found"}), 404)
    return jsonify(product_to_dict(product, include_warehouse=True))

@api_bp.route('/products/<string:product_code>', methods=['PUT'])
def update_product_full(product_code):
    product = Products.query.get(product_code)
    if not product:
        return make_response(jsonify({"error": "Product not found"}), 404)
    data = request.get_json()
    if not data:
        return make_response(jsonify({"error": "No input data"}), 400)
    valid, msg = validate_product_data(data, partial=False)
    if not valid:
        return make_response(jsonify({"error": msg}), 400)

    product.productName = data['productName']
    product.productLine = data['productLine']
    product.productScale = data.get('productScale', '')
    product.productVendor = data['productVendor']
    product.productDescription = data.get('productDescription', '')
    product.quantityInStock = data['quantityInStock']
    product.warehouseCode = data['warehouseCode']
    product.buyPrice = data['buyPrice']
    product.MSRP = data['MSRP']
    db.session.commit()
    return jsonify(product_to_dict(product, include_warehouse=True))

@api_bp.route('/products/<string:product_code>', methods=['PATCH'])
def update_product_partial(product_code):
    product = Products.query.get(product_code)
    if not product:
        return make_response(jsonify({"error": "Product not found"}), 404)
    data = request.get_json()
    if not data:
        return make_response(jsonify({"error": "No input data"}), 400)
    valid, msg = validate_product_data(data, partial=True)
    if not valid:
        return make_response(jsonify({"error": msg}), 400)

    for field in ['productName', 'productLine', 'productScale', 'productVendor',
                  'productDescription', 'quantityInStock', 'warehouseCode', 'buyPrice', 'MSRP']:
        if field in data:
            setattr(product, field, data[field])
    db.session.commit()
    return jsonify(product_to_dict(product, include_warehouse=True))

@api_bp.route('/products/<string:product_code>', methods=['DELETE'])
def delete_product(product_code):
    product = Products.query.get(product_code)
    if not product:
        return make_response(jsonify({"error": "Product not found"}), 404)
    db.session.delete(product)
    db.session.commit()
    return '', 204

@api_bp.route('/products/stats/price-by-line', methods=['GET'])
def stats_price_by_line():
    results = db.session.query(
        Products.productCode,
        Products.productLine,
        func.min(Products.buyPrice).label('min_price'),
        func.max(Products.buyPrice).label('max_price'),
        func.avg(Products.buyPrice).label('avg_price')
    ).group_by(Products.productLine).all()
    data = []
    for row in results:
        data.append({
            "id" : row.productCode,
            "Группа": row.productLine,
            "Минимальная стоимость": float(row.min_price) if row.min_price else None,
            "Максимальная стоимость": float(row.max_price) if row.max_price else None,
            "Средняя стоимость": float(row.avg_price) if row.avg_price else None
        })
    return jsonify(data)

@api_bp.route('/products/stats/stock-by-warehouse', methods=['GET'])
def stats_stock_by_warehouse():
    results = db.session.query(
        Warehouses.warehouseCode,
        Warehouses.warehouseName,
        func.min(Products.quantityInStock).label('min_stock'),
        func.max(Products.quantityInStock).label('max_stock'),
        func.avg(Products.quantityInStock).label('avg_stock')
    ).join(Products, Warehouses.warehouseCode == Products.warehouseCode)\
     .group_by(Warehouses.warehouseCode, Warehouses.warehouseName).all()
    data = []
    for row in results:
        data.append({
            "id": row.warehouseCode,
            "Группа": row.warehouseName,
            "Минимальная стоимость": float(row.min_stock),
            "Максимальная стоимость": float(row.max_stock),
            "Средняя стоимость": float(row.avg_stock) if row.avg_stock else None
        })
    return jsonify(data)

@api_bp.route('/products/stats/msrp-by-vendor', methods=['GET'])
def stats_msrp_by_vendor():

    results = db.session.query(
        Products.productCode,
        Products.productVendor,
        func.min(Products.MSRP).label('min_msrp'),
        func.max(Products.MSRP).label('max_msrp'),
        func.avg(Products.MSRP).label('avg_msrp')
    ).group_by(Products.productVendor).all()
    data = []
    for row in results:
        data.append({
            "id": row.productCode,
            "Группа": row.productVendor,
            "Минимальная стоимость": float(row.min_msrp) if row.min_msrp else None,
            "Максимальная стоимость": float(row.max_msrp) if row.max_msrp else None,
            "Средняя стоимость": float(row.avg_msrp) if row.avg_msrp else None
        })
    return jsonify(data)


@api_bp.route('/quizzes', methods=['GET'])
def get_quizzes():
    quizzes = Quiz.query.options(db.joinedload(Quiz.tasks)).order_by(Quiz.id).all()
    return jsonify([{
        "id": q.id,
        "type": q.type,
        "title": q.title,
        "tasks": [{"question": t.question, "answer": t.answer} for t in q.tasks]
    } for q in quizzes])