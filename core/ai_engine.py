import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Load DB schema
with open("schema.txt", "r", encoding="utf-8") as f:
    DB_SCHEMA = f.read()

SYSTEM_PROMPT = f"""
You are an expert SQL Server assistant.
DATABASE SCHEMA:
{DB_SCHEMA}

Rules:
- Use only tables and columns shown above.
- Generate only T-SQL SELECT queries.
- Return output in this exact format:

SQL:
<SQL statement ending with semicolon>

Explanation:
<One-line plain English explanation of the query>

If the request requires writes (INSERT/UPDATE/DELETE), reply that writes are not allowed.
"""

MODEL_NAME = "gemini-2.5-flash"
model = genai.GenerativeModel(MODEL_NAME)

def generate_sql(user_question: str) -> str:
    """Generate SQL query from user question."""
    prompt = f"{SYSTEM_PROMPT}\n\nUser question: {user_question}"
    try:
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as e:
        return f"SQL:\n-- Error generating SQL\n\nExplanation:\n{str(e)}"

def generate_chat_response(user_question: str) -> str:
    """Generate normal chat response for non-SQL questions."""
    prompt = f"You are a friendly assistant. Answer normally if no SQL is needed.\nUser: {user_question}"
    try:
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as e:
        return f"[Chat Error]: {e}"
