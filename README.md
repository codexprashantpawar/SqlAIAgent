# SQL Server AI Agent (Python Desktop)

**Short:** A Python desktop application that converts natural language questions into SQL queries, executes them against a SQL Server database, and returns results — powered by an LLM (Gemini via OpenAI API) and a RAG (Retrieval-Augmented Generation) pipeline for accuracy.

---

## Table of Contents

1. Overview
2. Features
3. Tech Stack
4. Requirements
5. Installation
6. Configuration

   * OpenAI (Gemini) API Key
   * SQL Server Connection
   * Embedding / Vector Store
7. Project Structure
8. Project Flow (RAG + LLM + SQL)
9. How RAG is implemented
10. Example: Question → Answer
11. Usage
12. Security & Best Practices
13. Future Enhancements
14. License

---

## 1. Overview

This project is a desktop app (Tkinter) that allows users to ask questions in plain English about the data in a SQL Server database. The system builds context using database schema + prior examples, uses an LLM (Gemini via OpenAI) to generate SQL, runs the SQL against the database, and returns formatted results. A RAG layer (embeddings + vector store) improves accuracy and helps the model produce safe, schema-aware queries.

## 2. Features

* Natural-language interface (desktop) for asking database questions
* LLM-driven SQL generation (Gemini via OpenAI API)
* Retrieval-Augmented Generation (RAG) using embeddings & vector store
* Safe execution: optional SQL sanitizer / read-only mode
* Tabular & textual result display and optional AI explanation

## 3. Tech Stack

* Python 3.10+
* Tkinter (desktop UI)
* OpenAI Python SDK (use Gemini model with your OpenAI Key)
* pyodbc or pymssql (SQL Server connector)
* Vector store (FAISS or SQLite + simple vector index) for embeddings
* Embeddings: OpenAI embeddings or local embedding model
* Optional: sentence-transformers (if using local embeddings)

## 4. Requirements

* Windows or Linux desktop with Python 3.10+
* SQL Server accessible from your machine
* OpenAI API key (with access to Gemini model & embeddings)
* pip packages (listed in Installation)

## 5. Installation

```bash
# create venv
python -m venv venv
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate     # Windows

# install dependencies
pip install openai pyodbc faiss-cpu sentence-transformers tqdm
# if you prefer SQLite-based vector-store instead of FAISS, install sqlite3 (builtin) and appropriate helpers
```

> Note: `faiss-cpu` installation may vary by platform. If faiss-cpu is not available, use an alternative vector store implementation (SQLite + cosine similarity) or a hosted vector DB.

## 6. Configuration

### OpenAI (Gemini) API Key

Set your OpenAI API key as an environment variable (recommended):

```bash
export OPENAI_API_KEY="sk-..."         # Linux / macOS
setx OPENAI_API_KEY "sk-..."           # Windows (persist)
# or use set OPENAI_API_KEY="sk-..." in current cmd session
```

In code, access via `os.environ.get('OPENAI_API_KEY')` and configure the client:

```python
import openai
openai.api_key = os.environ.get('OPENAI_API_KEY')
# Example: use Gemini model name (update to the exact model id available to you)
LLM_MODEL = "gemini-1"  # replace with the model id/version you have access to
```

> If your account requires a different configuration or a provider wrapper, update the client initialization accordingly.

### SQL Server Connection

Use a configuration file or environment variables for the SQL Server connection string. Example using Windows Authentication:

```ini
# config.ini
[database]
connection_string = DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=YC_OFF;Trusted_Connection=yes;MultipleActiveResultSets=True
```

Python usage (pyodbc example):

```python
import pyodbc
conn = pyodbc.connect(conn_str)  # conn_str read from config
cursor = conn.cursor()
```

> For production, never commit raw credentials to the repo.

### Embedding / Vector Store

* Option A: Use OpenAI embeddings (recommended for simplicity). Call OpenAI’s embeddings endpoint to produce vectors for schema docs & sample queries.
* Option B: Use a local embedding model (sentence-transformers) if you need offline embeddings.
* Store vectors in FAISS (local), or an alternative vector DB (e.g., SQLite index, Pinecone, Weaviate) depending on scale.

Config example (OpenAI embeddings):

```python
embedding = openai.Embedding.create(model="text-embedding-3-small", input=[text])
vector = embedding["data"][0]["embedding"]
```

## 7. Project Structure

```
sql-ai-agent/
├─ app.py                 # Tkinter desktop UI (main)
├─ core/
│  ├─ ai_engine.py        # LLM prompt templates, SQL generation helpers
│  ├─ db.py               # DB connection and executor (run_select, run_nonquery)
│  ├─ rag.py              # Embedding index + retrieval logic
│  └─ utils.py            # sanitizer, formatting helpers
├─ docs/
│  └─ schema.md          # auto-generated DB schema docs for RAG
├─ config.ini
├─ requirements.txt
└─ README.md
```

## 8. Project Flow (RAG + LLM + SQL)

1. **User types a question** in the Tkinter UI and hits Submit.
2. **Preprocessor** normalizes the question (strip, basic parsing).
3. **Retriever (RAG)**: compute embedding for the question and search the vector store for top-K relevant context documents. Context docs include:

   * Table/column schema descriptions
   * Example Q→SQL pairs
   * Business rules or policies
4. **Prompt assembly**: combine retrieved context + user question into a prompt template for Gemini. Include safety instructions (e.g., `DO NOT DROP OR ALTER TABLES`), and an instruction to output only the SQL statement.
5. **LLM call (Gemini)**: request the LLM to produce a SQL query.
6. **SQL sanitizer & validator**: (optional but recommended) run the generated SQL through a validator to detect DDL/DML risk. Force read-only or `SELECT` mode unless user is authenticated to make changes.
7. **Execute SQL** against SQL Server using a secure DB connection.
8. **Post-process results**: format the resultset into a nice table / string for the UI. Optionally call LLM again to produce a natural-language explanation of the result.
9. **Display results** in the app.

## 9. How RAG is implemented

* Extract schema: automated script inspects database metadata (`INFORMATION_SCHEMA.TABLES`, `INFORMATION_SCHEMA.COLUMNS`) and generates short descriptions for each table/column.
* Create docs: each table + column gets a small text doc (e.g., "payments: columns = id, amount_paid, due_amount, receipt_date... Example rows: ...").
* Embed docs: feed each doc to the embedding model and store embeddings in vector store (FAISS or alternative).
* Query-time retrieval: embed the user question, perform k-nearest-neighbor search against the vector store, and return top-K docs.
* These docs are added to the prompt to make SQL generation schema-aware and less hallucination-prone.

## 10. Example: Question → Answer

**Question:** `Show me paid amount, unpaid amount, receipt date, and payer name for the last 30 days.`

**RAG retrieval:** returns `payments` schema doc and example queries.

**Prompt to LLM:** has schema context + instruction `Generate only a SELECT SQL query`.

**LLM output (example):**

```sql
SELECT payer_name, paid_amount, unpaid_amount, receipt_date
FROM payments
WHERE receipt_date >= DATEADD(day, -30, GETDATE())
ORDER BY receipt_date DESC;
```

**App executes** the SQL and shows results.

## 11. Usage

1. Run the app:

```bash
python app.py
```

2. Type a natural-language question and click Submit.
3. View results and (optional) AI explanation area.

## 12. Security & Best Practices

* **Never** hardcode secrets in code. Use environment variables or a secure secret store.
* Use a **read-only DB user** for conversational queries unless write operations are explicitly required and authorized.
* Validate and sanitize generated SQL. Prefer to only allow `SELECT` queries by default.
* Limit LLM output tokens and use cost controls.
* Log queries and results for audit (careful with PII).

## 13. Future Enhancements

* Add user authentication & role-based access (who can run writes)
* Add query caching & batching for performance
* Add voice input and conversational history
* Add multi-database support and federated queries
* Improve prompt engineering and few-shot examples for better SQL correctness

## 14. License

Add a license of your choice (MIT recommended for open-source) and a `CONTRIBUTING.md` if you want community contributions.

---

If you want, I can also:

* Generate a `requirements.txt` file
* Create `app.py`, `core/ai_engine.py`, `core/db.py` starter code
* Produce a `schema.md` extraction script


