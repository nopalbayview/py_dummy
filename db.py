import  psycopg2

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="crud",
        user="postgres",
        password="B4yupy",
        port="5434"
    )
    return conn