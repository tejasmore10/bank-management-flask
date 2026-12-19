# Bank Management - Flask + MySQL web app
# ---------------------------------------
# REST API and page routes for customers, accounts, deposits, withdrawals,
# transfers and transaction history, backed by a MySQL database.
#
# Originally stored as "Bank Management.py"; renamed to app.py (no spaces).
# Code is unchanged apart from reading the MySQL host/user/password from
# environment variables instead of having them typed into the file.
# The HTML templates the page routes need (customers.html, accounts.html,
# transactions.html) were not part of the files provided - see README.

import os

from flask import Flask, render_template, request, jsonify
from flask_mysqldb import MySQL
import MySQLdb

app = Flask(__name__)

# ---------------- MySQL Config ----------------
# Connection details are read from environment variables so that no
# credentials are stored in the repository (see README: Configuration).
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = 'bank_management'   # created automatically by init_db()

# ---------------- Initialize DB ----------------
def init_db():
    # Connect without specifying DB first
    conn = MySQLdb.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        passwd=app.config['MYSQL_PASSWORD']
    )
    cur = conn.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS bank_management")
    conn.commit()
    conn.close()

    # Use Flask app context for Flask-MySQLdb
    with app.app_context():
        mysql = MySQL(app)
        cur = mysql.connection.cursor()

        # Customers table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                email VARCHAR(100),
                phone VARCHAR(20)
            )
        """)

        # Accounts table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer_id INT,
                account_type VARCHAR(50),
                balance FLOAT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        # Transactions table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                account_id INT,
                type VARCHAR(20),
                amount FLOAT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(id)
            )
        """)

        mysql.connection.commit()
        cur.close()
    return mysql

mysql = init_db()

# ---------------- Templates ----------------
# These render files from the templates/ folder.
@app.route('/')
def home():
    return render_template('customers.html')

@app.route('/accounts')
def accounts_page():
    return render_template('accounts.html')

@app.route('/transactions')
def transactions_page():
    return render_template('transactions.html')

# ---------------- API Endpoints ----------------

# Customers
@app.route('/api/customers', methods=['GET', 'POST'])
def customers_api():
    cur = mysql.connection.cursor()
    if request.method == 'GET':
        cur.execute("SELECT * FROM customers")
        rows = cur.fetchall()
        cur.close()
        customers = [{'id': r[0], 'name': r[1], 'email': r[2], 'phone': r[3]} for r in rows]
        return jsonify(customers)
    else:
        data = request.get_json()
        cur.execute("INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s)",
                    (data['name'], data['email'], data['phone']))
        mysql.connection.commit()
        cur.close()
        return jsonify({'message': 'Customer added successfully'})

# Accounts with customer names
@app.route('/api/accounts', methods=['GET', 'POST'])
def accounts_api():
    cur = mysql.connection.cursor()
    if request.method == 'GET':
        cur.execute("""
            SELECT a.id, c.name, a.account_type, a.balance
            FROM accounts a
            JOIN customers c ON a.customer_id = c.id
        """)
        rows = cur.fetchall()
        accounts = [{'id': r[0], 'customer_name': r[1], 'account_type': r[2], 'balance': r[3]} for r in rows]
        cur.close()
        return jsonify(accounts)
    else:
        data = request.get_json()
        cur.execute("INSERT INTO accounts (customer_id, account_type, balance) VALUES (%s, %s, %s)",
                    (data['customer_id'], data['account_type'], data['balance']))
        mysql.connection.commit()
        cur.close()
        return jsonify({'message': 'Account added successfully'})

# Deposit
@app.route('/api/deposit', methods=['POST'])
def deposit():
    data = request.get_json()
    account_id = data['account_id']
    amount = float(data['amount'])
    cur = mysql.connection.cursor()
    cur.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, account_id))
    cur.execute("INSERT INTO transactions (account_id, type, amount) VALUES (%s, 'Deposit', %s)", (account_id, amount))
    mysql.connection.commit()
    cur.close()
    return jsonify({'message': 'Deposit successful'})

# Withdraw
@app.route('/api/withdraw', methods=['POST'])
def withdraw():
    data = request.get_json()
    account_id = data['account_id']
    amount = float(data['amount'])
    cur = mysql.connection.cursor()
    cur.execute("SELECT balance FROM accounts WHERE id = %s", (account_id,))
    balance = cur.fetchone()[0]
    if balance < amount:
        cur.close()
        return jsonify({'message': 'Insufficient balance'}), 400
    cur.execute("UPDATE accounts SET balance = balance - %s WHERE id = %s", (amount, account_id))
    cur.execute("INSERT INTO transactions (account_id, type, amount) VALUES (%s, 'Withdraw', %s)", (account_id, amount))
    mysql.connection.commit()
    cur.close()
    return jsonify({'message': 'Withdraw successful'})

# Transfer
# ------------------- Transfer Money -------------------
@app.route('/api/transfer', methods=['POST'])
def transfer_money():
    data = request.get_json()
    from_account = data.get('from_account')
    to_account = data.get('to_account')
    amount = float(data.get('amount', 0))

    if from_account == to_account:
        return jsonify({'message': 'Cannot transfer to the same account'}), 400

    cur = mysql.connection.cursor()

    # Check balances
    cur.execute("SELECT balance FROM accounts WHERE id=%s", (from_account,))
    sender = cur.fetchone()
    if not sender or sender[0] < amount:
        cur.close()
        return jsonify({'message': 'Insufficient funds'}), 400

    cur.execute("SELECT balance FROM accounts WHERE id=%s", (to_account,))
    receiver = cur.fetchone()
    if not receiver:
        cur.close()
        return jsonify({'message': 'Receiver account not found'}), 400

    # Perform transfer
    cur.execute("UPDATE accounts SET balance = balance - %s WHERE id=%s", (amount, from_account))
    cur.execute("UPDATE accounts SET balance = balance + %s WHERE id=%s", (amount, to_account))

    # Record transactions
    cur.execute("INSERT INTO transactions (account_id, type, amount) VALUES (%s, %s, %s)",
                (from_account, 'Transfer Out', amount))
    cur.execute("INSERT INTO transactions (account_id, type, amount) VALUES (%s, %s, %s)",
                (to_account, 'Transfer In', amount))

    mysql.connection.commit()
    cur.close()
    return jsonify({'message': 'Transfer successful'})


# Transactions
@app.route('/api/transactions/<int:account_id>', methods=['GET'])
def get_transactions(account_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM transactions WHERE account_id = %s ORDER BY date DESC", (account_id,))
    rows = cur.fetchall()
    cur.close()
    transactions = [{'id': r[0], 'account_id': r[1], 'type': r[2], 'amount': r[3], 'date': str(r[4])} for r in rows]
    return jsonify(transactions)

# ---------------- Run Flask ----------------
if __name__ == '__main__':
    app.run(debug=True)
