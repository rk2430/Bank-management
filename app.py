from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "Rajesh_123"

# ---------------- DB CONNECTION ----------------
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- CREATE TABLES ----------------
def create_tables():
    conn = get_db_connection()

    # users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            balance INTEGER DEFAULT 0
        )
    ''')

    # transactions table (IMPORTANT)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            type TEXT,
            amount INTEGER,
            balance INTEGER,
            date TEXT
        )
    ''')

    conn.commit()
    conn.close()

create_tables()


# ---------------- HELPERS ----------------
def get_user(username):
    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM users WHERE username = ?',
        (username,)
    ).fetchone()
    conn.close()
    return user


def add_transaction(username, t_type, amount, balance):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO transactions (username, type, amount, balance, date) VALUES (?, ?, ?, ?, ?)",
        (username, t_type, amount, balance, datetime.now().strftime("%Y-%m-%d %H:%M"))
    )
    conn.commit()
    conn.close()


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return render_template("signup.html", msg="Passwords do not match")

        if get_user(username):
            return render_template("signup.html", msg="Username already exists")

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (username, password, balance) VALUES (?, ?, ?)",
            (username, password, 0)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = get_user(username)

        if user and user["password"] == password:
            session["user"] = username
            return redirect(url_for("dashboard"))

        return render_template("login.html", msg="Invalid username or password")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if not session.get("user"):
        return redirect(url_for("login"))
    return render_template("dashboard.html")


# ---------------- BALANCE ----------------
@app.route("/balance")
def balance():
    if not session.get("user"):
        return redirect(url_for("login"))

    user = get_user(session["user"])
    return render_template("balance.html", current_balance=user["balance"])


# ---------------- DEPOSIT ----------------
@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = int(request.form["amount"])

        if amount <= 0:
            msg = "Invalid amount"
        else:
            user = get_user(session["user"])
            new_balance = user["balance"] + amount

            conn = get_db_connection()
            conn.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_balance, session["user"])
            )
            conn.commit()
            conn.close()

            add_transaction(session["user"], "Deposit", amount, new_balance)

            msg = f"₹{amount} deposited successfully"

        return render_template("deposit.html", msg=msg)

    return render_template("deposit.html")


# ---------------- WITHDRAW ----------------
@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = int(request.form["amount"])
        user = get_user(session["user"])

        if amount <= 0:
            msg = "Invalid amount"
        elif amount > user["balance"]:
            msg = "Insufficient balance"
        else:
            new_balance = user["balance"] - amount

            conn = get_db_connection()
            conn.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_balance, session["user"])
            )
            conn.commit()
            conn.close()

            add_transaction(session["user"], "Withdraw", amount, new_balance)

            msg = f"₹{amount} withdrawn successfully"

        return render_template("withdraw.html", msg=msg)

    return render_template("withdraw.html")


# ---------------- TRANSFER ----------------
@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":
        to_user = request.form["to_user"]
        amount = int(request.form["amount"])

        sender = get_user(session["user"])
        receiver = get_user(to_user)

        if not receiver:
            msg = "User not found"
        elif amount <= 0:
            msg = "Invalid amount"
        elif amount > sender["balance"]:
            msg = "Insufficient balance"
        else:
            new_sender_balance = sender["balance"] - amount
            new_receiver_balance = receiver["balance"] + amount

            conn = get_db_connection()
            conn.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_sender_balance, session["user"])
            )
            conn.execute(
                "UPDATE users SET balance=? WHERE username=?",
                (new_receiver_balance, to_user)
            )
            conn.commit()
            conn.close()

            # store BOTH sides
            add_transaction(session["user"], "Transfer Out", amount, new_sender_balance)
            add_transaction(to_user, "Transfer In", amount, new_receiver_balance)

            msg = f"₹{amount} transferred to {to_user}"

        return render_template("transfer.html", msg=msg)

    return render_template("transfer.html")


# ---------------- MINI STATEMENT ----------------
@app.route("/ministatement")
def ministatement():
    if not session.get("user"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    transactions = conn.execute(
        "SELECT * FROM transactions WHERE username=? ORDER BY id DESC LIMIT 10",
        (session["user"],)
    ).fetchall()
    conn.close()

    return render_template("mini_statement.html", transactions=transactions)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)