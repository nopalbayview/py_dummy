import re
from flask import Blueprint, render_template, request, redirect, jsonify, flash
from flask_login import login_required, current_user
from app.models.user_model import (
    get_user,
    count_user,
    create_user,
    update_user,
    delete_user,
    get_users_datatable,
    username_exist,
    get_user_by_email
)

user_bp = Blueprint('user', __name__)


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


def validate_realname(realname):
    if not realname or len(realname.strip()) == 0:
        return 'Nama lengkap wajib diisi.'
    
    if len(realname.strip()) < 3:
        return 'Nama lengkap minimal 3 karakter.'
    
    if len(realname.strip()) > 255:
        return 'Nama lengkap maksimal 255 karakter.'
    
    return None


def validate_user(name, realname, email, user_id=None):

    name_error = validate_name(name)
    if name_error:
        return name_error

    realname_error = validate_realname(realname)
    if realname_error:
        return realname_error

    if username_exist(name):
        if not user_id or name != get_user(user_id)[1]:
            return f'Nama "{name}" sudah digunakan.'

    if not validate_email(email):
        return 'Format email tidak valid.'

    existing_user = get_user_by_email(email)

    if existing_user:
        if not user_id or existing_user['id'] != user_id:
            return f'Email "{email}" sudah digunakan.'

    return None


# ========================
# VIEW
# ========================

@user_bp.route('/users')
@login_required
def index():
    return render_template("index.html")

@user_bp.route('/dashboard')
@login_required
def dashboard():
    from app.models.user_model import count_user
    from app.models.item_model import count_item
    from app.models.customer_model import count_customer
    from app.models.request_model import count_request
    total_users = count_user()
    total_items = count_item()
    total_customers = count_customer()
    total_requests = count_request()
    return render_template("dashboard.html", total_users=total_users, total_items=total_items, 
    total_customers=total_customers, total_requests=total_requests)


# ========================
# DATATABLE DATA
# ========================

@user_bp.route('/users-data')
@login_required
def get_users():

    start = int(request.args.get('start', 0))
    length = int(request.args.get('length', 10))
    search = request.args.get('search[value]', '')
    order_column = request.args.get('order[0][column]')
    order_dir = request.args.get('order[0][dir]', 'asc')

    if order_column:
        order_column = int(order_column)

    result = get_users_datatable(start, length, search, order_column, order_dir)

    data = []
    row_num = start + 1

    for user in result['data']:
        data.append([
            row_num,
            user['name'],
            user.get('realname', ''),
            user['email'],
            user['id']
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

@user_bp.route('/get-user/<int:id>')
def get_user_data(id):

    user = get_user(id)

    return jsonify({
        "id": user[0],
        "name": user[1],
        "realname": user[2],
        "email": user[3]
    })


# ========================
# CREATE USER
# ========================

@user_bp.route('/create/', methods=['POST'])
@login_required
def create():

    name = request.form.get('name')
    realname = request.form.get('realname')
    email = request.form.get('email')
    password = request.form.get('password', '')

    if not password or len(password) < 6:
        return jsonify({"error": "Password minimal 6 karakter"}), 400

    error = validate_user(name, realname, email)

    if error:
        return jsonify({"error": error}), 400

    create_user(name, realname, email, password)

    return jsonify({"success": True})


# ========================
# UPDATE USER
# ========================

@user_bp.route('/update/<int:id>', methods=['POST'])
@login_required
def update(id):

    name = request.form.get('name')
    realname = request.form.get('realname')
    email = request.form.get('email')
    password = request.form.get('password', '')

    user = get_user(id)

    if not user:
        return jsonify({"error": "User tidak ditemukan"}), 404

    error = validate_user(name, realname, email, id)

    if error:
        return jsonify({"error": error}), 400

    password_value = password if password else None
    update_user(id, name, realname, email, password_value)

    return jsonify({"success": True})


# ========================
# DELETE USER
# ========================

@user_bp.route('/delete/<int:id>')
@login_required
def delete(id):

    delete_user(id)

    return jsonify({"success": True})