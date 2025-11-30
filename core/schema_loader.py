from core.db import get_connection

def load_schema():
    conn = get_connection()
    cursor = conn.cursor()

    # Get all tables + views
    cursor.execute("""
        SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE
        FROM INFORMATION_SCHEMA.TABLES
        ORDER BY TABLE_NAME
    """)
    tables = cursor.fetchall()

    schema = ""

    for schema_name, table_name, table_type in tables:
        schema += f"\n[{table_type}] {schema_name}.{table_name}\n"

        cursor.execute(f"""
            SELECT COLUMN_NAME, DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = '{table_name}'
            ORDER BY ORDINAL_POSITION
        """)
        columns = cursor.fetchall()

        for col_name, data_type in columns:
            schema += f" - {col_name}: {data_type}\n"

    return schema


if __name__ == "__main__":
    # Write directly to UTF-8 file
    schema_text = load_schema()
    with open("schema.txt", "w", encoding="utf-8") as f:
        f.write(schema_text)

    print("✅ Schema exported to schema.txt in UTF-8 encoding.")
