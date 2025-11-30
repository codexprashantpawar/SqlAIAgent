def extract_sql(ai_output: str) -> str:
    # Extract text between "SQL:" and "Explanation:"
    lines = ai_output.splitlines()
    sql_lines = []
    capture = False
    for line in lines:
        if line.strip().upper().startswith("SQL:"):
            capture = True
            after = line.split(":", 1)[1].strip()
            if after:
                sql_lines.append(after)
            continue
        if capture:
            if line.strip().upper().startswith("EXPLANATION:"):
                break
            sql_lines.append(line)
    return "\n".join(sql_lines).strip()
