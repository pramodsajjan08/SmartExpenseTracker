import os
import sqlite3
from datetime import date, datetime
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

# SQLite database. On Render's free service, local files may be erased on redeploy/restart.
DATABASE = os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "expenses.db"))
os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Entertainment", "Other"]

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    with sqlite3.connect(DATABASE) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)
        db.commit()

@app.route("/", methods=["GET"])
def dashboard():
    db = get_db()
    today = date.today().isoformat()
    month = date.today().strftime("%Y-%m")
    total = db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses").fetchone()[0]
    today_total = db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE expense_date = ?", (today,)).fetchone()[0]
    month_total = db.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(expense_date, 1, 7) = ?", (month,)).fetchone()[0]
    recent = db.execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC LIMIT 8").fetchall()
    category_rows = db.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses GROUP BY category ORDER BY total DESC
    """).fetchall()
    return render_template("dashboard.html", total=total, today_total=today_total,
                           month_total=month_total, recent=recent, categories=category_rows,
                           today=today)

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    expense_date = request.form.get("expense_date", "")
    notes = request.form.get("notes", "").strip()
    try:
        amount = float(request.form.get("amount", "0"))
        parsed_date = datetime.strptime(expense_date, "%Y-%m-%d").date()
        if not title or amount <= 0 or category not in CATEGORIES:
            raise ValueError
    except (ValueError, TypeError):
        flash("Please enter a valid title, positive amount, category and date.", "error")
        return redirect(url_for("dashboard"))

    db = get_db()
    db.execute("INSERT INTO expenses (title, amount, category, expense_date, notes) VALUES (?, ?, ?, ?, ?)",
               (title, amount, category, parsed_date.isoformat(), notes))
    db.commit()
    flash("Expense added successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    db = get_db()
    db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    db.commit()
    flash("Expense deleted.", "success")
    return redirect(request.referrer or url_for("dashboard"))

@app.route("/reports")
def reports():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        month = date.today().strftime("%Y-%m")
    db = get_db()
    rows = db.execute("""
        SELECT * FROM expenses WHERE substr(expense_date, 1, 7) = ?
        ORDER BY expense_date DESC, id DESC
    """, (month,)).fetchall()
    total = sum(row["amount"] for row in rows)
    category_rows = db.execute("""
        SELECT category, SUM(amount) AS total FROM expenses
        WHERE substr(expense_date, 1, 7) = ?
        GROUP BY category ORDER BY total DESC
    """, (month,)).fetchall()
    daily_rows = db.execute("""
        SELECT expense_date, SUM(amount) AS total FROM expenses
        WHERE substr(expense_date, 1, 7) = ?
        GROUP BY expense_date ORDER BY expense_date
    """, (month,)).fetchall()
    return render_template("reports.html", month=month, rows=rows, total=total,
                           categories=category_rows, daily=daily_rows)

@app.route("/health")
def health():
    return {"status": "ok"}

with app.app_context():
    init_db()

if __name__ == "__main__":
    app.run(debug=True)
