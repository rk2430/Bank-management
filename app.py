from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "Rajesh_123"

# Dummy user accounts
accounts = [
    {"username": "rajesh", "password": "1234", "balance": 5000, "transactions": []},
    {"username": "nitish", "password": "2345", "balance": 6000, "transactions": []},
    {"username": "ravi", "password": "3456", "balance": 7000, "transactions": []}
]


# Helper function to get logged-in user
def get_user(username):
    for acc in accounts:
        if acc["username"] == username:
            return acc
    return None


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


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


# ---------------- WITHDRAW ----------------
@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if not session.get("user"):
        return redirect(url_for("login"))

    user = get_user(session["user"])

    if request.method == "POST":
        amount = int(request.form["amount"])

        if amount <= 0:
            msg = "Enter a valid amount"
        elif amount > user["balance"]:
            msg = "Insufficient balance"
        else:
            user["balance"] -= amount
            user["transactions"].append(("Withdraw", -amount))
            msg = f"₹{amount} withdrawn successfully"

        return render_template("withdraw.html", msg=msg)

    return render_template("withdraw.html")


# ---------------- DEPOSIT ----------------
@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if not session.get("user"):
        return redirect(url_for("login"))

    user = get_user(session["user"])

    if request.method == "POST":
        amount = int(request.form["amount"])

        if amount <= 0:
            msg = "Enter a valid amount"
        else:
            user["balance"] += amount
            user["transactions"].append(("Deposit", amount))
            msg = f"₹{amount} deposited successfully"

        return render_template("deposit.html", msg=msg)

    return render_template("deposit.html")


# ---------------- TRANSFER ----------------
@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if not session.get("user"):
        return redirect(url_for("login"))

    sender = get_user(session["user"])

    if request.method == "POST":
        to_user = request.form["to_user"]
        amount = int(request.form["amount"])
        receiver = get_user(to_user)

        if not receiver:
            msg = "User not found"
        elif amount <= 0:
            msg = "Invalid amount"
        elif amount > sender["balance"]:
            msg = "Insufficient balance"
        else:
            sender["balance"] -= amount
            receiver["balance"] += amount

            sender["transactions"].append(("Transfer Sent", -amount))
            receiver["transactions"].append(("Transfer Received", amount))
            msg = f"₹{amount} transferred to {to_user}"

        return render_template("transfer.html", msg=msg)

    return render_template("transfer.html")


# ---------------- MINI STATEMENT ----------------
@app.route("/ministatement")
def ministatement():
    if not session.get("user"):
        return redirect(url_for("login"))

    user = get_user(session["user"])
    return render_template("ministatement.html", transactions=user["transactions"])


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
