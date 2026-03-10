from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'western_mobiles_secret'

# ---------- DATABASE CONNECTION ----------
def get_db():
    return sqlite3.connect('billing.db')

# ---------- HOME PAGE ----------
@app.route('/')
def index():
    return render_template('index.html')

# ---------- ADD BILL ----------
@app.route('/add_bill', methods=['POST'])
def add_bill():
    customer = request.form['customer']
    phone = request.form['phone']
    service = request.form['service']
    amount = request.form['amount']
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Validation
    if not customer or not phone or not service or not amount:
        flash("All fields are required!")
        return redirect(url_for('index'))

    with get_db() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO bills (customer_name, phone, service, amount, date) VALUES (?, ?, ?, ?, ?)",
            (customer, phone, service, amount, date)
        )
        con.commit()

    flash("Bill added successfully!")
    return redirect(url_for('bills'))

# ---------- VIEW ALL BILLS ----------
@app.route('/bills')
def bills():
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT * FROM bills")
        all_bills = cur.fetchall()
    return render_template('bills.html', bills=all_bills)

# ---------- PRINT BILL ----------
@app.route('/print/<int:bill_id>')
def print_bill(bill_id):
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT * FROM bills WHERE id = ?", (bill_id,))
        bill = cur.fetchone()
    return render_template('print_bill.html', bill=bill)

# ---------- DAILY TOTAL ----------
@app.route('/daily_total')
def daily_total():
    today = datetime.now().strftime("%Y-%m-%d")

    with get_db() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT SUM(amount) FROM bills WHERE date LIKE ?",
            (today + '%',)
        )
        total = cur.fetchone()[0]

    if total is None:
        total = 0

    return render_template('daily_total.html', total=total, date=today)
@app.route('/search', methods=['GET', 'POST'])
def search():
    bills = []
    phone = ""

    if request.method == 'POST':
        phone = request.form['phone']

        with get_db() as con:
            cur = con.cursor()
            cur.execute(
                "SELECT * FROM bills WHERE phone = ?",
                (phone,)
            )
            bills = cur.fetchall()

    return render_template('search.html', bills=bills, phone=phone)


# ---------- RUN APP ----------
if __name__ == '__main__':
    app.run(debug=True)
