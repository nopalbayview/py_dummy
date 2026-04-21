import psycopg2
import datetime
from psycopg2.extras import RealDictCursor
#from app.models.customer_model import get_connection

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="crud_py",
        user="postgres",
        password="bayu123",
        port="5434"
    )
    return conn

# ========================
# GENERATE REQ CODE
# ========================
def generate_request_code():
    now = datetime.datetime.now()
    return f"REQ/{now.strftime('%Y/%m/%d')}/{now.strftime('%H%M%S')}"

# ========================
# CREATE
# ========================
def create_request(customer_id, notes):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    request_code = generate_request_code()

    cur.execute(
        """INSERT INTO requests (request_code, customer_id, notes)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (request_code, customer_id, notes))

    request_id = cur.fetchone()['id']
    conn.commit()
    cur.close()
    conn.close()

    return request_id


def insert_request_detail(request_id, item_id, price, qty):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """INSERT INTO requests_dt (request_id, item_id, price, qty)
            VALUES (%s, %s, %s, %s)
        """, (request_id, item_id, price, qty))

    conn.commit()
    cur.close()
    conn.close()


def update_total_price(request_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE requests
        SET total_price = (
            SELECT COALESCE(SUM(price * qty), 0)
            FROM requests_dt
            WHERE request_id = %s
        )
        WHERE id = %s
    """, (request_id, request_id))

    conn.commit()
    cur.close()
    conn.close()


def get_request_details(request_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT rd.*, i.product AS item_name
        FROM requests_dt rd
        JOIN items i ON rd.item_id = i.id
        WHERE rd.request_id = %s
    """, (request_id,))

    data = cur.fetchall()
    cur.close()
    conn.close()

    return data


# ========================
# GET SINGLE
# ========================
def get_request(id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT r.*, c.name AS customer_name
        FROM requests r
        JOIN customers c ON r.customer_id = c.id
        WHERE r.id = %s
    """, (id,))

    data = cur.fetchone()

    cur.close()
    conn.close()

    return data


# ========================
# UPDATE
# ========================
def update_request(id, customer_id, notes):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE requests
        SET customer_id=%s, notes=%s,
        updated_at = CURRENT_TIMESTAMP
        WHERE id=%s
    """, (customer_id, notes, id))

    conn.commit()
    cur.close()
    conn.close()


def update_request_details(request_id, details):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM requests_dt WHERE request_id = %s", (request_id,))

    for d in details:
        cur.execute(
            """INSERT INTO requests_dt (request_id, item_id, price, qty)
                VALUES (%s, %s, %s, %s)
            """, (request_id, d['item_id'], d['price'], d['qty']))

    conn.commit()
    cur.close()
    conn.close()

    update_total_price(request_id)


# ========================
# DELETE
# ========================
def delete_request(id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM requests_dt WHERE request_id = %s", (id,))
    cur.execute("DELETE FROM requests WHERE id=%s", (id,))

    conn.commit()
    cur.close()
    conn.close()

def count_request():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM requests")
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return total

# ========================
# DATATABLE (JOIN)
# ========================
def get_requests_datatable(start, length, search_value, order_column, order_dir):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    base_query = """
        SELECT 
            r.id,
            r.request_code,
            c.name AS customer_name,
            COALESCE(SUM(rd.price * rd.qty), 0) AS total_price,
            r.notes
        FROM requests r
        JOIN customers c ON r.customer_id = c.id
        LEFT JOIN requests_dt rd ON rd.request_id = r.id
        GROUP BY r.id, r.request_code, c.name, r.notes
    """

    if search_value:
        where_clause = """WHERE c.name ILIKE %s OR r.request_code ILIKE  %s
        """
        search_pattern = f"%{search_value}%"

        data_query = base_query + where_clause
        count_query = """
            SELECT COUNT(DISTINCT r.id) as count
            FROM requests r
            JOIN customers c ON r.customer_id = c.id
        """ + where_clause

        params = (search_pattern, search_pattern)
    else:
        data_query = base_query
        count_query = "SELECT COUNT(*) FROM requests"
        params = ()

    cur.execute(count_query, params)
    total = cur.fetchone()['count']

    columns = ['r.id', 'r.request_code', 'c.name', 'total_price', 'r.notes']
    order_by = f" ORDER BY {columns[order_column]} {order_dir}" if order_column is not None else " ORDER BY r.id"

    data_query += order_by + " LIMIT %s OFFSET %s"

    cur.execute(data_query, params + (length, start))
    data = cur.fetchall()

    cur.close()
    conn.close()

    return {
        "data": data,
        "total_records": total
    }