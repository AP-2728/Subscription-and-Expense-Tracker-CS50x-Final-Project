#Taken the initial flask setup from Problem Set 9: Finance
import flask

from datetime import datetime, timedelta, date
from helper import login_required, date_calc
from cs50 import SQL
from flask import Flask, flash, request, redirect, render_template, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)


db = SQL("sqlite:///expenses.db")

db.execute("PRAGMA foreign_keys = ON;")

#Disable response caching adapted from cs50 Finance
@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    id = session["user_id"]
    username = db.execute("SELECT username FROM users WHERE id = ?", id)

    one_time_stats = db.execute("SELECT SUM(amount) FROM one_time_expenses WHERE user_id = ? AND state = 1", id)
    sub_stats = db.execute("SELECT SUM(amount) FROM subscriptions WHERE user_id = ? AND state = 1", id)

    try:
        if sub_stats[0]["SUM(amount)"] is None:
            sub_stats = 0
        else:
            sub_stats = sub_stats[0]["SUM(amount)"]
    except IndexError:
        sub_stats = 0
    try:
        if one_time_stats[0]["SUM(amount)"] is None:
            one_time_stats = 0
        else:
            one_time_stats = one_time_stats[0]["SUM(amount)"]
    except IndexError:
        one_time_stats = 0

    total = sub_stats
    one_time_total = one_time_stats

    spendings = {"Subscriptions_Total":total, "One_time_total":one_time_total}

    return render_template("index.html", username=username[0]["username"], spendings=spendings)

#My implementation of register from Finance
@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            flash("Must provide username")
            return redirect("/register")
        if not password:
            flash("Must provide password")
            return redirect("/register")
        if confirmation != password:
            flash("Passwords do not match")
            return redirect("/register")

        hash = generate_password_hash(password)

        try:
            new_user = db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", username, hash)
        except:
            flash("Username unavailable")
            return redirect("/register")

        session["user_id"] = new_user

        return redirect("/")
    else:
        return render_template("register.html")


#Adapted from cs50 Finance
@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            flash("must provide username")
            return redirect("/login")

        # Ensure password was submitted
        elif not request.form.get("password"):
            flash("must provide password")
            return redirect("/login")

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            flash("invalid username and/or password")
            return redirect("/login")

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


#Adapted from cs50 Finance
@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/subscriptions")
@login_required
def subscriptions():
    """Show a page with all active subscriptions """
    rows = db.execute("SELECT * FROM subscriptions WHERE user_id = ?", session["user_id"])
    return render_template("subscriptions.html",subscriptions=rows)


@app.route("/subscriptions/add", methods=["GET", "POST"])
@login_required
def add():
    """Allows user to add a reoccuring subscription"""
    if request.method == "POST":
        name = request.form.get("name")
        if not name:
            flash("Must provide the name of the subscription")
            return redirect("/subscriptions/add")

        amount = request.form.get("amount")
        try:
            amount = float(amount)
        except:
            flash("Amount must be a number")
            return redirect("/subscriptions/add")

        if amount <= 0:
            flash("Must provide a positive cost for the subscription")
            return redirect("/subscriptions/add")

        frequency = request.form.get("frequency")
        if not frequency:
            flash("Must provide the frequency at which the subscription is renewed")
            return redirect("/subscriptions/add")

        start_date = request.form.get("start_date")
        if not start_date:
            flash("Must provide the date of the subscription")
            return redirect("/subscriptions/add")
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        due_date = date_calc(start_date, frequency)

        db.execute("INSERT INTO subscriptions (user_id, name, amount, frequency, start_date, due_date) VALUES (?, ?, ?, ?, ?, ?)",
                   session["user_id"], name, amount, frequency, start_date, due_date)

        flash("Subscription added!")
        return redirect("/subscriptions")

    else:
        return render_template("add.html")


@app.route("/expenses")
@login_required
def expenses():
    rows = db.execute("SELECT * FROM one_time_expenses WHERE user_id = ?", session["user_id"])
    return render_template("expenses.html", expenses=rows)


@app.route("/expenses/add", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        name = request.form.get("name")
        if not name:
            flash("Must provide the name of the expense")
            return redirect("/expenses/add")

        category = request.form.get("category")
        if not category:
            flash("Must provide a category")
            return redirect("/expenses/add")

        amount = request.form.get("amount")
        try:
            amount = float(amount)
        except:
            flash("Amount must be a number")
            return redirect("/expenses/add")

        if amount <= 0:
            flash("Must provide a positive cost for the expense")
            return redirect("/expenses/add")

        date_spent = request.form.get("date_spent")
        if not date_spent:
            flash("Must provide the date of the expense")
            return redirect("/expenses/add")

        date_spent = datetime.strptime(date_spent, "%Y-%m-%d").date()

        db.execute("INSERT INTO one_time_expenses (user_id, name, category, amount, date_spent) VALUES (?, ?, ?, ?, ?)",
                   session["user_id"], name, category, amount, date_spent)

        flash("Expense added successfully!")
        return redirect("/expenses")

    else:
        return render_template("add_expense.html")


#My implementation of a change password function from cs50 Finance
@app.route("/change", methods=["GET", "POST"])
@login_required
def change():
    """Allow users to change passwords"""
    if request.method == "POST":

        passw = request.form.get("password")

        if not passw:
            flash("must provide password")
            return redirect("/change")

        new_pass = request.form.get("new_password")

        if not new_pass:
            flash("must provide password")
            return redirect("/change")

        valid = request.form.get("validation")

        if not valid:
            flash("must provide validation")
            return redirect("/change")

        if new_pass != valid:
            flash("new password was not submitted twice correctly")
            return redirect("/change")

        rows = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])

        og_hash = rows[0]["hash"]
        if not check_password_hash(og_hash, passw):
            flash("incorrect password")
            return redirect("/change")

        hash = generate_password_hash(new_pass)

        db.execute("UPDATE users SET hash = ? WHERE id = ?", hash, session["user_id"])

        flash("Your password was changed successfully")
        return redirect("/")
    else:
        return render_template("change_pass.html")

#get statistics of all active subscriptions
@app.route("/stats")
@login_required
def statistics():
    user_id = session["user_id"]
    sub_stats = db.execute("SELECT SUM(amount) FROM subscriptions WHERE user_id = ? AND state = 1", user_id)
    sub_year = db.execute("SELECT SUM(amount) FROM subscriptions WHERE user_id = ? AND state = 1 AND frequency = ?", user_id, "Yearly")
    sub_month = db.execute("SELECT SUM(amount) FROM subscriptions WHERE user_id = ? AND state = 1 AND frequency = ?", user_id, "Monthly")
    sub_week = db.execute("SELECT SUM(amount) FROM subscriptions WHERE user_id = ? AND state = 1 AND frequency = ?", user_id, "Weekly")
    one_time_stats = db.execute("SELECT SUM(amount) FROM one_time_expenses WHERE user_id = ? AND state = 1", user_id)

    try:
        if sub_stats[0]["SUM(amount)"] is None:
            sub_stats = 0
        else:
            sub_stats = sub_stats[0]["SUM(amount)"]
    except IndexError:
        sub_stats = 0
    try:
        if sub_week[0]["SUM(amount)"] is None:
            sub_week = 0
        else:
            sub_week = sub_week[0]["SUM(amount)"]
    except IndexError:
        sub_week = 0
    try:
        if sub_month[0]["SUM(amount)"] is None:
            sub_month = 0
        else:
            sub_month = sub_month[0]["SUM(amount)"]
    except IndexError:
        sub_month = 0
    try:
        if sub_year[0]["SUM(amount)"] is None:
            sub_year = 0
        else:
            sub_year = sub_year[0]["SUM(amount)"]
    except IndexError:
        sub_year = 0
    try:
        if one_time_stats[0]["SUM(amount)"] is None:
            one_time_stats = 0
        else:
            one_time_stats = one_time_stats[0]["SUM(amount)"]
    except IndexError:
        one_time_stats = 0

    week = sub_week
    month = sub_month
    year = sub_year
    total = sub_stats
    one_time_total = one_time_stats
    spendings = {"Weekly_Subscriptions":week, "Monthly_Subscriptions":month, "Yearly_Subscriptions":year, "Subscriptions_Total":total, "One_time_total":one_time_total}

    return render_template("statistics.html",spendings=spendings)


@app.route("/subscriptions/actions", methods=["POST"])
@login_required
def actions():
    id = request.form.get("id")
    action = request.form.get("action")

    if not id or not action:
        flash("Missing subscription ID or action")
        return redirect("/subscriptions")

    if action == "activate":
        sub = db.execute("SELECT frequency FROM subscriptions WHERE id = ? AND user_id = ?", id, session["user_id"])
        frequency = sub[0]["frequency"]
        cur_date = date.today()
        new_due = date_calc(cur_date, frequency)
        db.execute("UPDATE subscriptions SET state = 1, due_date = ?, start_date = ? WHERE id = ? AND user_id = ?", new_due, cur_date, id, session["user_id"])

    elif action == "deactivate":
        db.execute("UPDATE subscriptions SET state = 0 WHERE id = ? AND user_id = ?", id, session["user_id"])

    return redirect("/subscriptions")


@app.route("/subscriptions/edit", methods=["GET", "POST"])
@login_required
def edit():
    if request.method == "GET":
        id = request.args.get("id")
        sub = db.execute("SELECT * FROM subscriptions WHERE id = ? AND user_id = ?", id, session["user_id"])
        return render_template("edit.html",sub=sub[0],id=sub[0]["id"])

    else:
        id = request.form.get("id")
        if not id:
            flash("Missing Subscription ID")
            return redirect("/subscriptions")
        name = request.form.get("name")
        if not name:
            flash("Must provide the name of the subscription")
            return redirect("/subscriptions")

        amount = request.form.get("amount")
        try:
            amount = float(amount)
        except:
            flash("Amount must be a number")
            return redirect("/subscriptions")

        if amount <= 0:
            flash("Must provide a positive cost for the subscription")
            return redirect("/subscriptions")

        frequency = request.form.get("frequency")
        if not frequency:
            flash("Must provide the frequency at which the subscription is renewed")
            return redirect("/subscriptions")

        start_date = request.form.get("start_date")
        if not start_date:
            flash("Must provide the date of the subscription")
            return redirect("/subscriptions")
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        due_date = date_calc(start_date, frequency)

        db.execute("UPDATE subscriptions SET name = ?, amount = ?, frequency = ?, start_date = ?, due_date = ? WHERE id = ? AND user_id = ?",
                    name, amount, frequency, start_date, due_date, id, session["user_id"])

        flash("Subscription Updated!")
        return redirect("/subscriptions")


@app.route("/expenses/delete", methods=["POST"])
@login_required
def delete_expense():
    id = request.form.get("id")
    action = request.form.get("delete")

    if not id or not action:
        flash("Missing subscription ID or action")
        return redirect("/expenses")

    if action == "delete":
        db.execute("UPDATE one_time_expenses SET state = 0 WHERE id = ? AND user_id = ?", id, session["user_id"])

    return redirect("/expenses")


@app.route("/subscriptions/delete", methods=["POST"])
@login_required
def delete_subscription():
    id = request.form.get("id")
    action = request.form.get("delete")

    if not id or not action:
        flash("Missing subscription ID or action")
        return redirect("/subscriptions")

    if action == "delete":
        db.execute("UPDATE subscriptions SET state = 2 WHERE id = ? AND user_id = ?", id, session["user_id"])

    return redirect("/subscriptions")






