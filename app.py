import sqlite3
from flask import Flask, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "supersecretkey"

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def page_template(title, body):
    return f"""
    <html>
        <head>
            <title>{title}</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    background: linear-gradient(to right, #4facfe, #00f2fe);
                    color: white;
                    text-align: center;
                    padding-top: 10%;
                }}
                h1 {{
                    font-size: 2.5em;
                    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                }}
                form {{
                    background: rgba(255, 255, 255, 0.1);
                    padding: 20px;
                    border-radius: 15px;
                    display: inline-block;
                }}
                input,button {{
                    padding: 10px;
                    border: none;
                    border-radius: 10px;
                    margin: 5px;
                }}
                button {{
                    background: #ff7eb3;
                    color: white;
                    font-weight: bold;
                    cursor: pointer;
                }}
                button:hover {{ background: #ff4e91; }}
                a {{ color: yellow; text-decoration: none; }}
                a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            {body}
        </body>
    </html>
    """

@app.route("/")
def home():
    if "username" in session:
        return page_template("Home", f"""
            <h1>Welcome back, {session['username']}! 🎉</h1>
            <a href='/logout'>Logout</a> |
            <a href='/confirm-delete'>Delete My Account</a>
        """)
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        if c.fetchone():
            conn.close()
            return page_template("Signup Error","<h3>❌ Username already exists.</h3><a href='/signup'>Try Again</a>")

        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",(username, password))
        conn.commit()
        conn.close()
        return page_template("Signup Success",f"<h3>✅ Signup successful! Welcome, {username}!</h3><a href='/login'>Go to Login</a>")

    return page_template("Sign Up", """
        <h1>Sign Up</h1>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required><br><br>
            <input type="password" name="password" placeholder="Password" required><br><br>
            <button type="submit">Sign Up</button>
        </form>
        <br><br><a href='/login'>Already have an account? Login</a>
    """)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db"); c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",(username, password))
        user = c.fetchone(); conn.close()

        if user:
            session["username"] = username
            return redirect(url_for("home"))
        return page_template("Login Error","<h3>❌ Invalid username or password.</h3><a href='/login'>Try Again</a>")

    return page_template("Login", """
        <h1>Login</h1>
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required><br><br>
            <input type="password" name="password" placeholder="Password" required><br><br>
            <button type="submit">Login</button>
        </form>
        <br><br><a href='/signup'>Don't have an account? Sign Up</a>
    """)

@app.route("/logout")
def logout():
    session.pop("username", None)
    return page_template("Logout","<h3>✅ You have been logged out.</h3><a href='/login'>Login Again</a>")

# =========== Delete with "234" confirmation ============
@app.route("/confirm-delete", methods=["GET", "POST"])
def confirm_delete():
    if "username" not in session:
        return redirect(url_for("login"))

    # POST = user submitted the confirmation code
    if request.method == "POST":
        confirmation_code = request.form.get("code", "")
        if confirmation_code == "235":
            username = session["username"]
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("DELETE FROM users WHERE username=?", (username,))
            conn.commit()
            conn.close()
            session.pop("username", None)
            return page_template(
                "Deleted",
                "<h3>✅ Your account has been deleted.</h3><a href='/signup'>Create a new account</a>",
            )
        else:
            # Wrong code — show form again with an error message
            return page_template(
                "Confirm Delete",
                """
                <h1>⚠️ Wrong code!</h1>
                <p>You must type <strong>235</strong> to delete the account.</p>
                <form method='POST'>
                    <input type='password' name='code' placeholder='Enter 235 to confirm'><br><br>
                    <button style="background:#ff4e4e; color:white; border:none; padding:10px 20px; border-radius:10px;">
                        Confirm Delete
                    </button>
                </form>
                <br><a href='/'>Cancel</a>
                """,
            )

    # GET = show confirmation form
    return page_template(
        "Confirm Delete",
        """
        <h1>⚠️ Delete Account</h1>
        <p>Type <strong>235</strong> to permanently delete your account.</p>
        <form method='POST'>
            <input type='password' name='code' placeholder='Enter 235 to confirm'><br><br>
            <button style="background:#ff4e4e; color:white; border:none; padding:10px 20px; border-radius:10px;">
                Confirm Delete
            </button>
        </form>
        <br><a href='/'>Cancel</a>
        """,
    )
# ======================================================

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
