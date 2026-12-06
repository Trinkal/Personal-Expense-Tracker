from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database connection
def get_db():
    return sqlite3.connect("expenses.db")

# Create database table
with get_db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            amount REAL,
            category TEXT,
            date TEXT
        )
    """)

    columns = [
        row[1] for row in
        conn.execute("PRAGMA table_info(expenses)").fetchall()
    ]

    if "date" not in columns:
        conn.execute("ALTER TABLE expenses ADD COLUMN date TEXT")

# Home page
@app.route('/')
def home():
    conn = get_db()

    expenses = conn.execute(
        "SELECT * FROM expenses"
    ).fetchall()

    total = sum(item[2] for item in expenses)

    conn.close()

    return render_template(
        'index.html',
        expenses=expenses,
        total=total
    )

@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    amount = request.form['amount']
    category = request.form['category']
    date = request.form['date']

    conn = get_db()

    conn.execute(
        "INSERT INTO expenses (title, amount, category, date) VALUES (?, ?, ?, ?)",
        (title, amount, category, date)
    )

    conn.commit()
    conn.close()

    return redirect('/')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()

    if request.method == 'POST':
        title = request.form['title']
        date = request.form['date']
        amount = request.form['amount']
        category = request.form['category']

        conn.execute(
            """UPDATE expenses
            SET title = ?, date = ?, amount = ?, category = ?
            WHERE id = ?""",
            (title, date, amount, category, id)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    expense = conn.execute(
        "SELECT * FROM expenses WHERE id = ?", (id,)
    ).fetchone()

    conn.close()

    if expense is None:
        return "Expense not found", 404

    return render_template('edit.html', expense=expense)

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')
if __name__ == '__main__':
    app.run(debug=True)