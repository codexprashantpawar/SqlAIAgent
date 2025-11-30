import tkinter as tk
from tkinter import scrolledtext
from core.ai_engine import generate_sql, generate_chat_response
from core.db import run_select

def ask_question():
    question = entry.get().strip()
    output_text.config(state="normal")
    output_text.delete(1.0, tk.END)

    if not question:
        return

    # Generate SQL from AI
    ai_out = generate_sql(question)

    if "SQL:" in ai_out:
        # Extract SQL and explanation
        sql_lines, explanation = [], ""
        is_sql = False
        for line in ai_out.splitlines():
            if line.upper().startswith("SQL:"):
                is_sql = True
                continue
            if line.upper().startswith("EXPLANATION:"):
                explanation = line.split(":", 1)[1].strip()
                is_sql = False
                continue
            if is_sql:
                sql_lines.append(line.strip())
        exec_sql = " ".join(sql_lines).strip() if sql_lines else None

        # Show explanation
        output_text.insert(tk.END, f"=== AI Explanation ===\n{explanation or '[No explanation provided]'}\n\n")

        # Run SQL and display as paragraph
        if exec_sql and not exec_sql.startswith("--"):
            try:
                results = run_select(exec_sql)
                if results:
                    for idx, row in enumerate(results, start=1):
                        row_text = ", ".join([str(col) for col in row])
                        output_text.insert(tk.END, f"{idx}. {row_text}\n")
                else:
                    output_text.insert(tk.END, "[No results found]\n")
            except Exception as e:
                output_text.insert(tk.END, f"[Error running SQL]: {e}\n")
        else:
            output_text.insert(tk.END, "[SQL not executed]\n")
    else:
        # Normal chat fallback
        chat_response = generate_chat_response(question)
        output_text.insert(tk.END, f"=== Chat Response ===\n{chat_response}\n")

    output_text.config(state="disabled")
    output_text.see(tk.END)

# ----------------- GUI Setup -----------------

root = tk.Tk()
root.title("SQL Server AI Agent")
root.geometry("1000x600")
root.configure(bg="#f5f5f5")

# Question input
frame_input = tk.Frame(root, bg="#f5f5f5")
frame_input.pack(pady=10, padx=10, fill=tk.X)

tk.Label(frame_input, text="Ask a question:", font=("Arial", 12), bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
entry = tk.Entry(frame_input, font=("Arial", 12), width=70)
entry.pack(side=tk.LEFT, padx=5)
tk.Button(frame_input, text="Submit", font=("Arial", 12, "bold"), bg="#4CAF50", fg="white", command=ask_question).pack(side=tk.LEFT, padx=5)

# Output display as scrolled text
output_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=25, font=("Arial", 11))
output_text.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)
output_text.config(state="disabled")

root.mainloop()
