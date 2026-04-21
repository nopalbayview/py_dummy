import re
from flask import Blueprint, render_template, request, redirect, jsonify, flash
from flask_login import login_required
from app.models.customer_model import (
    get_customer,
    count_customer,
    create_customer,
    update_customer,
    delete_customer,
    get_customers_datatable,
    name_exist,
    get_customer_by_email
)

customer_bp = Blueprint('customer', __name__)


# ========================
# HELPER VALIDATION
# ========================

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_name(name):
    if not name or len(name.strip()) == 0:
        return 'Nama wajib diisi.'
    
    if len(name.strip()) < 3:
        return 'Nama minimal 3 karakter.'
    
    if len(name.strip()) > 50:
        return 'Nama maksimal 50 karakter.'
    
    pattern = r'^[a-zA-Z\s\'-]+$'
    if not re.match(pattern, name.strip()):
        return 'Nama hanya boleh mengandung huruf, spasi, tanda petik, dan strip.'
    
    return None


def validate_phone(phone):
    if not phone or len(phone.strip()) == 0:
        return 'Phone wajib diisi.'
    
    if len(phone.strip()) < 10:
        return 'Phone minimal 10 karakter.'
    
    if len(phone.strip()) > 20:
        return 'Phone maksimal 20 karakter.'
    
    return None


def validate_customer(name, phone, email, address, id=None):

    name_error = validate_name(name)
    if name_error:
        return name_error

    phone_error = validate_phone(phone)
    if phone_error:
        return phone_error

    if name_exist(name):
        if not id or name != get_customer(id)[1]:
            return f'Nama "{name}" sudah digunakan.'

    if not validate_email(email):
        return 'Format email tidak valid.'

    existing_customer = get_customer_by_email(email)

    if existing_customer:
        if not id or existing_customer['id'] != id:
            return f'Email "{email}" sudah digunakan.'

    return None


# ========================
# VIEW
# ========================

@customer_bp.route('/customers')
@login_required
def index():
    return render_template("customers.html")

@customer_bp.route('/dashboard')
@login_required
def dashboard():
    total_customers = count_customer()
    return render_template("dashboard.html", total_customers=total_customers)


# ========================
# DATATABLE DATA
# ========================

@customer_bp.route('/customers-data')
@login_required
def get_customers():

    start = int(request.args.get('start', 0))
    length = int(request.args.get('length', 10))
    search = request.args.get('search[value]', '')
    order_column = request.args.get('order[0][column]')
    order_dir = request.args.get('order[0][dir]', 'asc')

    if order_column:
        order_column = int(order_column)

    result = get_customers_datatable(start, length, search, order_column, order_dir)

    data = []
    row_num = start + 1

    for customer in result['data']:
        data.append([
            row_num,
            customer['name'],
            customer.get('phone', ''),
            customer['email'],
            customer['address'],
            customer['id']
        ])
        row_num += 1

    return jsonify({
        'data': data,
        'recordsTotal': result['total_records'],
        'recordsFiltered': result['total_records'],
        'draw': int(request.args.get('draw', 1))
    })


# ========================
# GET USER (FOR MODAL EDIT)
# ========================

@customer_bp.route('/customers/get-customer/<int:id>')
def get_customer_data(id):

    customer = get_customer(id)

    if not customer:
        return jsonify({"error": "Item tidak ditemukan"}), 404

    return jsonify({
        "id": customer[0],
        "name": customer[1],
        "phone": customer[2],
        "email": customer[3],
        "address": customer[4]
    })


# ========================
# CREATE CUSTOMER
# ========================

@customer_bp.route('/customers/create/', methods=['POST'])
@login_required
def create():

    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')

    error = validate_customer(name, phone, email, address)

    if error:
        return jsonify({"error": error}), 400

    create_customer(name, phone, email, address)

    return jsonify({"success": True})


# ========================
# UPDATE USER
# ========================

@customer_bp.route('/customers/update/<int:id>', methods=['POST'])
@login_required
def update(id):

    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')

    customer = get_customer(id)

    if not customer:
        return jsonify({"error": "Customer tidak ditemukan"}), 404

    error = validate_customer(name, phone, email, address, id)

    if error:
        return jsonify({"error": error}), 400

    update_customer(id, name, phone, email, address)

    return jsonify({"success": True})


# ========================
# DELETE USER
# ========================

@customer_bp.route('/customers/delete/<int:id>')
@login_required
def delete(id):

    delete_customer(id)

    return jsonify({"success": True})