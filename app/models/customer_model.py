import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="crud_py",
        user="postgres",
        password="bayu123",
        port="5434"
    )

# ========================
# GET ALL (DATATABLE)
# ========================
def get_customers_datatable(start, length, search, order_column, order_dir):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    base_query = """
        SELECT id, name, phone, email, address
        FROM customers
    """

    params = []

    if search:
        base_query += """
        WHERE name ILIKE %s OR email ILIKE %s
        """
        params.extend([f"%{search}%", f"%{search}%"])

    count_query = "SELECT COUNT(*) FROM customers"
    cur.execute(count_query)
    total = cur.fetchone()['count']

    columns = ['id', 'name', 'phone', 'email', 'address']
    order_by = f" ORDER BY {columns[order_column]} {order_dir}" if order_column is not None else " ORDER BY id"

    base_query += order_by + " LIMIT %s OFFSET %s"
    params.extend([length, start])

    cur.execute(base_query, params)
    data = cur.fetchall()

    cur.close()
    conn.close()

    return {
        "data": data,
        "total_records": total
    }

# ========================
# GET SINGLE
# ========================
def get_customer(id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM customers WHERE id=%s", (id,))
    data = cur.fetchone()

    cur.close()
    conn.close()
    return data

# ========================
# CREATE
# ========================
def create_customer(name, phone, email, address):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO customers (name, phone, email, address)
        VALUES (%s, %s, %s, %s)
    """, (name, phone, email, address))

    conn.commit()
    cur.close()
    conn.close()

# ========================
# UPDATE
# ========================
def update_customer(id, name, phone, email, address):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE customers
        SET name=%s, phone=%s, email=%s, address=%s
        WHERE id=%s
    """, (name, phone, email, address, id))

    conn.commit()
    cur.close()
    conn.close()

# ========================
# DELETE
# ========================
def delete_customer(id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM customers WHERE id=%s", (id,))

    conn.commit()
    cur.close()
    conn.close()

# ========================
# COUNT
# ========================
def count_customer():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM customers")
    total = cur.fetchone()[0]

    cur.close()
    conn.close()
    return total

# ========================
# VALIDATION HELPERS
# ========================
def name_exist(name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM customers WHERE name=%s", (name,))
    exists = cur.fetchone()

    cur.close()
    conn.close()
    return exists is not None


def get_customer_by_email(email):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT * FROM customers WHERE email=%s", (email,))
    data = cur.fetchone()

    cur.close()
    conn.close()
    return data