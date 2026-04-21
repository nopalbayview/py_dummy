import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="crud_py",
        user="postgres",
        password="bayu123",
        port="5434"
    )
    return conn

def create_item(product, category, description):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO items (product, category, description) VALUES (%s, %s, %s)",
        (product, category, description)
    )
    conn.commit()
    cur.close()
    conn.close()

def get_item(id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM items WHERE id=%s", (id,))
    item = cur.fetchone()
    cur.close()
    conn.close()
    return item

def get_all_items():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM items ORDER BY id")
    items = cur.fetchall()
    cur.close()
    conn.close()
    return items

def count_item():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM items")
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return total    

def product_exist(product):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM items WHERE product=%s", (product,))
    item = cur.fetchone()
    cur.close()
    conn.close()
    return item is not None

def update_item(id, product, category, description):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE items SET product=%s, category=%s, description=%s WHERE id=%s",
    (product, category, description, id)
    )
    conn.commit()
    cur.close()
    conn.close()

def delete_item(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id=%s", (id,))
    conn.commit()
    cur.close()
    conn.close()

def get_items_datatable(start, length, search_value, order_column, order_dir):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    base_query = "SELECT id, product, category, description, created_at, updated_at FROM items"

    if search_value:
        where_clause = " WHERE product ILIKE %s OR category ILIKE %s OR description ILIKE %s"
        search_pattern = f"%{search_value}%"
        data_query = base_query + where_clause
        count_query = "SELECT COUNT(*) FROM items" + where_clause
        count_params = (search_pattern, search_pattern, search_pattern)
        data_params = (search_pattern, search_pattern, search_pattern)
    else:
        data_query = base_query
        count_query = "SELECT COUNT(*) FROM items"
        count_params = ()
        data_params = ()
    
    cur.execute(count_query, count_params)
    total_records = cur.fetchone()['count']
    
    if order_column is not None:
        columns = ['id', 'product', 'category', 'description', 'created_at', 'updated_at']
        order_by = f" ORDER BY {columns[order_column]} {order_dir}"
    else:
        order_by = " ORDER BY id"
    
    data_query += order_by + " LIMIT %s OFFSET %s"
    final_params = data_params + (length, start)
    
    cur.execute(data_query, final_params)
    items = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return {
        'data': items,
        'total_records': total_records
    }