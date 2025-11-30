import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

DB_DRIVER = os.getenv("DB_DRIVER")
DB_SERVER = os.getenv("DB_SERVER")
DB_NAME = os.getenv("DB_NAME")
DB_TRUST = os.getenv("DB_TRUST", "yes").lower() in ["yes", "true", "1"]

def get_connection():
    conn_str = (
        f"DRIVER={{{DB_DRIVER}}};SERVER={DB_SERVER};DATABASE={DB_NAME};"
        f"Trusted_Connection={'yes' if DB_TRUST else 'no'};Encrypt=yes;TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

def run_select(query: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query)
    try:
        result = cursor.fetchall()
        return [tuple(row) for row in result]
    except pyodbc.ProgrammingError:
        return []
    finally:
        cursor.close()
        conn.close()
