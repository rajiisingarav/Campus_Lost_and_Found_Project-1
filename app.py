from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = "campus_lost_found.db"

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, title TEXT NOT NULL,
            category TEXT NOT NULL, item_type TEXT NOT NULL,
            description TEXT NOT NULL, location TEXT NOT NULL,
            contact TEXT NOT NULL, status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS claims(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            message TEXT NOT NULL, status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        if count == 0:
            con.execute("INSERT OR IGNORE INTO users(name,email,password) VALUES(?,?,?)",
                        ("Demo Student", "demo@college.edu", generate_password_hash("demo123")))
            uid = con.execute("SELECT id FROM users WHERE email='demo@college.edu'").fetchone()[0]
            con.execute("""INSERT INTO items(user_id,title,category,item_type,description,location,contact)
                VALUES(?,?,?,?,?,?,?)""",
                (uid,"Blue Water Bottle","Accessories","Found","Blue bottle found near the library.","Library","demo@college.edu"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    q = request.args.get("q","").strip()
    kind = request.args.get("type","")
    sql = """SELECT items.*, users.name AS owner FROM items
             JOIN users ON users.id=items.user_id WHERE items.status='Open'"""
    args = []
    if q:
        sql += " AND (items.title LIKE ? OR items.description LIKE ? OR items.location LIKE ?)"
        args += [f"%{q}%"]*3
    if kind in ("Lost","Found"):
        sql += " AND items.item_type=?"
        args.append(kind)
    sql += " ORDER BY items.created_at DESC"
    with db() as con:
        items = con.execute(sql,args).fetchall()
    return render_template("index.html", items=items, q=q, kind=kind)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name=request.form["name"].strip()
        email=request.form["email"].strip().lower()
        password=request.form["password"]
        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                                (name,email,generate_password_hash(password)))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email=request.form["email"].strip().lower()
        with db() as con:
            user=con.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        if user and check_password_hash(user["password"],request.form["password"]):
            session["user_id"]=user["id"]
            session["name"]=user["name"]
            return redirect(url_for("index"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/report", methods=["GET","POST"])
@login_required
def report():
    if request.method == "POST":
        fields=[request.form.get(x,"").strip() for x in
                ("title","category","item_type","description","location","contact")]
        if not all(fields):
            flash("Please complete every field.", "error")
        else:
            with db() as con:
                con.execute("""INSERT INTO items(user_id,title,category,item_type,description,location,contact)
                    VALUES(?,?,?,?,?,?,?)""",(session["user_id"],*fields))
            flash("Your item report has been posted.", "success")
            return redirect(url_for("index"))
    return render_template("report.html")

@app.route("/item/<int:item_id>")
def item_detail(item_id):
    with db() as con:
        item=con.execute("""SELECT items.*,users.name AS owner FROM items
            JOIN users ON users.id=items.user_id WHERE items.id=?""",(item_id,)).fetchone()
    if not item:
        flash("Item not found.", "error")
        return redirect(url_for("index"))
    return render_template("item.html",item=item)

@app.route("/claim/<int:item_id>", methods=["POST"])
@login_required
def claim(item_id):
    message=request.form.get("message","").strip()
    if not message:
        flash("Please add a short message.", "error")
    else:
        with db() as con:
            exists=con.execute("SELECT id FROM items WHERE id=? AND status='Open'",(item_id,)).fetchone()
            if exists:
                con.execute("INSERT INTO claims(item_id,user_id,message) VALUES(?,?,?)",
                            (item_id,session["user_id"],message))
                flash("Claim request sent.", "success")
            else:
                flash("This item is no longer available.", "warning")
    return redirect(url_for("item_detail",item_id=item_id))

@app.route("/my-reports")
@login_required
def my_reports():
    with db() as con:
        items=con.execute("SELECT * FROM items WHERE user_id=? ORDER BY created_at DESC",
                          (session["user_id"],)).fetchall()
    return render_template("my_reports.html",items=items)

@app.route("/close/<int:item_id>", methods=["POST"])
@login_required
def close_item(item_id):
    with db() as con:
        con.execute("UPDATE items SET status='Closed' WHERE id=? AND user_id=?",
                    (item_id,session["user_id"]))
    flash("Report marked as closed.", "success")
    return redirect(url_for("my_reports"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
