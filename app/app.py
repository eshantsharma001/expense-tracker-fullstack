import os
from functools import wraps
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "super-secret-key")  #for sign browser login cookies

def get_db():                                         #function to open mysql connection
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),              #mysql container hostname ("db" in Docker)
        user=os.getenv("DB_USER", "root"),            #mysql usrname
        password=os.getenv("DB_PASSWORD", "root123"), #mysql pass
        database=os.getenv("DB_NAME", "expense_db")   #DB name created by init.sql
    )

def login_required(f):                  #security lock to protect pvt changes
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:          #check if user is logged in
            return redirect(url_for("login")) #if not logged in, send to login page
        return f(*args, **kwargs)             #if logged in, allow access to page
    return wrapper

@app.route("/register", methods=["GET", "POST"])   # Page $ form for creating an ACC
def register():
    if request.method == "POST":         #Submit the sign up form
        username = request.form["username"].strip()
        pw_hash = generate_password_hash(request.form["password"])
        conn = get_db()  #open mysql connection
        cur = conn.cursor()  # create cursor to run sql cmmds
        try:
            cur.execute("INSERT INTO users (username, password_hash) VALUES (%s,%s)",(username, pw_hash))  # save user
            conn.commit()         # Permanently save changes to MySql
            flash("Account created! Please log in.", "success")    # Shows succces mssg on nxt page
            return redirect(url_for("login"))       # Redirect user to login page
        except mysql.connector.IntegrityError:     # trigger if username already exist in DB
            flash("Username already taken.", "danger")  # show red error alert
        finally:
            cur.close()         # Close SQL cursor
            conn.close()        # close MySQL connection
    return render_template("register.html")   # Registeration Form HTML page

@app.route("/login", methods=["GET","POST"])   # page & form handler for logging in
def login():
    if request.method == "POST":        # When user submits the Login form
        username = request.form["username"].strip()         #get typed username
        password = request.form["password"]                 # get typed plain text pass
        conn = get_db()                                     # open mysql connection
        cur = conn.cursor(dictionary=True)    # Return db rows as Python dictionaries
        cur.execute("SELECT * FROM users WHERE username = %s",(username,))                      #look up user in DB
        user = cur.fetchone()           # grab the matching user record or none
        cur.close()             #close cursor
        conn.close()            #close DB connection
        if user and check_password_hash(user["password_hash"], password):   # verify user and pass exist and matches
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")                       # Main home route (dashboard)
@login_required
def dashboard():
    conn = get_db()                      # Open MySql connection
    cur = conn.cursor(dictionary=True)   #return row as dictionaries
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()
    cur.execute("""
        SELECT e.id, e.amount, e.description, e.expense_date, c.name AS category
        FROM expenses e JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = %s ORDER BY e.expense_date DESC
    """, (session["user_id"],))             # Fetch only this user's expenses(newest first)
    expenses = cur.fetchall()               # store user's expense rows
    total = sum(row["amount"] for row in expenses)  # calculate total money spent
    cur.close()         # Close cursor
    conn.close()        # close connection
    return render_template("dashboard.html", expenses=expenses, categories=categories, total=total)

@app.route("/add", methods=["POST"])    # Form handler to add a new expense
@login_required
def add():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (user_id, category_id, amount, description, expense_date) VALUES (%s, %s, %s, %s, %s)",
        (session["user_id"], request.form["category_id"], request.form["amount"], request.form["description"], request.form["expense_date"])
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("dashboard"))   # Refresh dashboard to show new expense

@app.route("/delete/<int:id>", methods=["POST"]) # Button handler to delete an expense id
@login_required
def delete(id):
    conn = get_db()
    cur = conn.cursor()         # create SQL cursor
    cur.execute("DELETE FROM expenses WHERE id = %s AND user_id = %s", (id, session["user_id"]))
    conn.commit()
    cur.close()                 # close cursor
    conn.close()                # close connection
    return redirect(url_for("dashboard"))       # Refresh dashboard

if __name__ == "__main__":              # Run directly if started with "python app.py"
    app.run(host="0.0.0.0", port=5000)  # Listen on all container interfaces on port 5000

