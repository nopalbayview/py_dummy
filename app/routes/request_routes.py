from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from psycopg2.extras import RealDictCursor
from app.models.request_model import (
    create_request,
    get_request,
    update_request,
    delete_request,
    get_requests_datatable,
    get_connection,
    insert_request_detail,
    update_total_price,
    get_request_details,
    count_request,
    update_request_details
)

request_bp = Blueprint('request', __name__)


# ========================
# VIEW
# ========================
@request_bp.route('/requests')
@login_required
def index():
    return render_template("requests.html")

@request_bp.route('/dashboard')
@login_required
def dashboard():
    total_requests = count_request()
    return render_template("dashboard.html", total_requests=total_requests)


# ========================
# DATATABLE
# ========================
@request_bp.route('/requests/requests-data')
@login_required
def requests_data():

    start = int(request.args.get('start', 0))
    length = int(request.args.get('length', 10))
    search = request.args.get('search[value]', '')
    order_column = request.args.get('order[0][column]')
    order_dir = request.args.get('order[0][dir]', 'asc')

    if order_column:
        order_column = int(order_column)

    result = get_requests_datatable(start, length, search, order_column, order_dir)

    data = []
    no = start + 1

    for r in result['data']:
        data.append([
            no,
            r['request_code'],
            r['customer_name'],
            r['total_price'],
            r['notes'],
            r['id']
        ])
        no += 1

    return jsonify({
        'data': data,
        'recordsTotal': result['total_records'],
        'recordsFiltered': result['total_records'],
        'draw': int(request.args.get('draw', 1))
    })


# ========================
# GET (EDIT MODAL)
# ========================
@request_bp.route('/requests/<int:id>')
@login_required
def get_data(id):

    data = get_request(id)

    if not data:
        return jsonify({"error": "Data tidak ditemukan"}), 404

    return jsonify(data)

# New page edit

@request_bp.route('/requests/edit/<int:id>', methods=['GET'])
@login_required
def edit_page(id):
    data = get_request(id)
    return render_template("request_form.html", mode="edit", data=data)


# ========================
# CREATE
# ========================
@request_bp.route('/requests/create', methods=['POST'])
@login_required
def create():
    data = request.get_json()
    
    customer_id = data.get('customer_id')
    notes = data.get('notes')
    details = data.get('details', [])

    request_id = create_request(customer_id, notes) 

    for d in details:
        insert_request_detail(
            request_id,
            d['item_id'],
            d['price'],
            d['qty']
        )
    update_total_price(request_id)

    return jsonify({"success": True})

@request_bp.route('/requests/create', methods=['GET'])
@login_required
def create_page():
    return render_template("request_form.html", mode="create")

# ========================
# UPDATE
# ========================
@request_bp.route('/requests/update/<int:id>', methods=['POST'])
@login_required
def update(id):
    data = request.get_json()
    
    customer_id = data.get('customer_id')
    notes = data.get('notes')
    details = data.get('details', [])

    if not customer_id:
        return jsonify({"error": "Customer wajib dipilih"}), 400

    if not details or len(details) == 0:
        return jsonify({"error": "Minimal 1 item wajib diisi"}), 400

    update_request(id, customer_id, notes)
    update_request_details(id, details)

    return jsonify({"success": True})


# ========================
# DELETE
# ========================
@request_bp.route('/requests/delete/<int:id>')
@login_required
def delete(id):

    delete_request(id)

    return jsonify({"success": True})


# ========================
# DROPDOWN SELECT2
# ========================
@request_bp.route('/requests/customers-dropdown')
@login_required
def customers_dropdown():
    term = request.args.get('term', '')
    
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT id, name 
        FROM customers
        WHERE name ILIKE %s
        LIMIT 10
        """, (f"%{term}%",))

    data = cur.fetchall()

    result = []
    for row in data:
        result.append({
            "id": row['id'],
            "text": row['name']
        })

    cur.close()
    conn.close()

    return jsonify(result)


@request_bp.route('/requests/items-dropdown')
@login_required
def items_dropdown():
    term = request.args.get('term', '')

    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT id, product 
        FROM items
        WHERE product ILIKE %s
        LIMIT 10
        """, (f"%{term}%",))

    data = cur.fetchall()

    result = []
    for row in data:
        result.append({
            "id": row['id'],
            "text": row['product']
        })

    cur.close()
    conn.close()
    
    return jsonify(result)

@request_bp.route('/requests/<int:id>/details')
@login_required
def get_details(id):
    data = get_request_details(id)
    return jsonify(data)