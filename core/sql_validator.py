def validate_sql(sql: str):
    """
    Very basic SQL validator:
    - Only allows SELECT queries.
    - Blocks INSERT, UPDATE, DELETE, DROP, ALTER.
    """
    sql_upper = sql.strip().upper()
    forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "MERGE"]
    for word in forbidden:
        if sql_upper.startswith(word):
            return False, f"SQL starts with forbidden keyword: {word}"
    # Allow only SELECT statements
    if not sql_upper.startswith("SELECT"):
        return False, "Only SELECT statements are allowed."
    return True, None
