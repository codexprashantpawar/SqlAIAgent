from core.db import get_connection

try:
    conn = get_connection()
    print("Connected Successfully!")
    cursor = conn.cursor()
    cursor.execute("SELECT TOP 5 * FROM INFORMATION_SCHEMA.TABLES")
    
    for row in cursor.fetchall():
        print(row)

except Exception as e:
    print("Error:", e)
