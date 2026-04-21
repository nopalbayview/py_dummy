import re
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from app.models.item_model import (
    get_item,
    count_item,
    create_item,
    update_item,
    delete_item,
    get_items_datatable,
    product_exist
)

item_bp = Blueprint('item', __name__)

def validate_product(product):
    if not product or len(product.strip()) == 0:
        return 'Product wajib diisi.'
    
    if len(product.strip()) < 3:
        return 'Product minimal 3 karakter.'

    if len(product.strip()) > 255:
        return 'Product maksimal 255 karakter.'

    # Hanya huruf, angka, spasi, titik, petik, strip
    pattern = r'^[a-zA-Z0-9\s\'.-]+$'
    if not re.match(pattern, product.strip()):
        return 'Product hanya boleh mengandung huruf, angka, spasi, titik, tanda petik, dan strip.'
    
    return None


def validate_category(category):
    if not category or len(category.strip()) == 0:
        return 'Category wajib diisi.'
    
    if len(category.strip()) > 100:
        return 'Category maksimal 100 karakter.'
    
    return None


def validate_item(product, category, item_id=None):
    product_error = validate_product(product)
    if product_error:
        return product_error

    category_error = validate_category(category)
    if category_error:
        return category_error

    if product_exist(product):
        if item_id:
            existing = get_item(item_id)
            if existing and existing['product'] != product:
                return f'Product "{product}" sudah digunakan.'
        elif not item_id:
            return f'Product "{product}" sudah digunakan.'
    
    return None

# VIEW

@item_bp.route('/items')
@login_required
def index():
    return render_template("items.html")

@item_bp.route('/dashboard')
@login_required
def dashboard():
    total_items = count_item()
    return render_template("dashboard.html", total_items=total_items)

# DATATABLES

@item_bp.route('/items-data')
@login_required
def get_items():

    start = int(request.args.get('start', 0))
    length = int(request.args.get('length', 10))
    search = request.args.get('search[value]', '')
    order_column = request.args.get('order[0][column]')
    order_dir = request.args.get('order[0][dir]', 'asc')

    if order_column:
        order_column = int(order_column)

    result = get_items_datatable(start, length, search, order_column, order_dir)

    data = []
    row_num = start + 1

    for item in result['data']:
        data.append([
            row_num,
            item['product'],
            item['category'],
            item.get('description', ''),
            item['id']
        ])
        row_num += 1

    return jsonify({
        'data': data,
        'recordsTotal': result['total_records'],
        'recordsFiltered': result['total_records'],
        'draw': int(request.args.get('draw', 1))
    })

# ========================
# GET ITEM (FOR MODAL EDIT)
# ========================

@item_bp.route('/items/<int:id>')
def get_item_data(id):

    item = get_item(id)
    
    if not item:
        return jsonify({"error": "Item tidak ditemukan"}), 404

    return jsonify({
        "id": item['id'],
        "product": item['product'],
        "category": item['category'],
        "description": item.get('description', '')
    })


# ========================
# CREATE ITEM
# ========================

@item_bp.route('/items/create', methods=['POST'])
@login_required
def create():

    product = request.form.get('product')
    category = request.form.get('category')
    description = request.form.get('description', '')

    error = validate_item(product, category)

    if error:
        return jsonify({"error": error}), 400

    create_item(product, category, description)

    return jsonify({"success": True})


# ========================
# UPDATE ITEM
# ========================

@item_bp.route('/items/update/<int:id>', methods=['POST'])
@login_required
def update(id):

    product = request.form.get('product')
    category = request.form.get('category')
    description = request.form.get('description', '')

    item = get_item(id)

    if not item:
        return jsonify({"error": "Item tidak ditemukan"}), 404

    error = validate_item(product, category, id)

    if error:
        return jsonify({"error": error}), 400

    update_item(id, product, category, description)

    return jsonify({"success": True})


# ========================
# DELETE ITEM
# ========================

@item_bp.route('/items/delete/<int:id>')
@login_required
def delete(id):

    delete_item(id)

    return jsonify({"success": True})  