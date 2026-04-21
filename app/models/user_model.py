import psycopg2
from psycopg2.extras import RealDictCursor
from flask_login import UserMixin
import bcrypt

class User(UserMixin):
    def __init__(self, id, name, realname, email, password=None):
        self.id = id
        self.name = name
        self.realname = realname
        self.email = email
        self.password = password

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="crud_py",
        user="postgres",
        password="bayu123",
        port="5434"
    )
    return conn

def get_all_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users ORDER BY id")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return users

def count_user():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    total = cur.fetchone()[0]
    cur.close()
    conn.close()
    return total

def get_user(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id=%s", (id,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

def create_user(name, realname, email, password):
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, realname, email, password) VALUES (%s, %s, %s, %s)",
        (name, realname, email, hashed.decode('utf-8'))
    )
    conn.commit()
    cur.close()
    conn.close()

def get_user_by_name(name):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM users WHERE name=%s", (name,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

def get_user_by_email(email):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

def username_exist(name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE name=%s", (name,))
    user = cur.fetchone()

    cur.close()
    conn.close()

    return user is not None

def update_user(id, name, realname, email, password=None):
    conn = get_connection()
    cur = conn.cursor()
    if password:
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cur.execute(
            "UPDATE users SET name=%s, realname=%s, email=%s, password=%s WHERE id=%s",
            (name, realname, email, hashed.decode('utf-8'), id)
        )
    else:
        cur.execute(
            "UPDATE users SET name=%s, realname=%s, email=%s WHERE id=%s",
            (name, realname, email, id)
        )
    conn.commit()
    cur.close()
    conn.close()


def delete_user(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (id,))
    conn.commit()
    cur.close()
    conn.close()


def get_users_datatable(start, length, search_value, order_column, order_dir):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Base query dengan SELECT
    base_query = "SELECT * FROM users"
    
    if search_value:
        where_clause = " WHERE name ILIKE %s OR realname ILIKE %s OR email ILIKE %s"
        search_pattern = f"%{search_value}%"
        data_query = base_query + where_clause
        count_query = "SELECT COUNT(*) FROM users" + where_clause
        count_params = (search_pattern, search_pattern, search_pattern)
        data_params = (search_pattern, search_pattern, search_pattern)
    else:
        data_query = base_query
        count_query = "SELECT COUNT(*) FROM users"
        count_params = ()
        data_params = ()
    
    cur.execute(count_query, count_params)
    total_records = cur.fetchone()['count']
    
    if order_column is not None:
        columns = ['id', 'name', 'realname', 'email']
        order_by = f" ORDER BY {columns[order_column]} {order_dir}"
    else:
        order_by = " ORDER BY id"
    
    data_query += order_by + " LIMIT %s OFFSET %s"
    final_params = data_params + (length, start)
    
    cur.execute(data_query, final_params)
    users = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return {
        'data': users,
        'total_records': total_records
    }
