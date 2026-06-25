from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

DB = "library.db"


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        available INTEGER DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS members(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS issues(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        member_id INTEGER,
        issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/books", methods=["GET", "POST"])
def books():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]

        cur.execute(
            "INSERT INTO books(title,author) VALUES (?,?)",
            (title, author)
        )
        conn.commit()

    search = request.args.get("search", "")

    if search:
        cur.execute(
            "SELECT * FROM books WHERE title LIKE ?",
            (f"%{search}%",)
        )
    else:
        cur.execute("SELECT * FROM books")

    books = cur.fetchall()

    conn.close()

    return render_template(
        "books.html",
        books=books
    )


@app.route("/members", methods=["GET", "POST"])
def members():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        cur.execute(
            "INSERT INTO members(name,email) VALUES (?,?)",
            (name, email)
        )
        conn.commit()

    cur.execute("SELECT * FROM members")
    members = cur.fetchall()

    conn.close()

    return render_template(
        "members.html",
        members=members
    )


@app.route("/issue", methods=["GET", "POST"])
def issue():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":

        book_id = request.form["book_id"]
        member_id = request.form["member_id"]

        cur.execute(
            "INSERT INTO issues(book_id,member_id) VALUES (?,?)",
            (book_id, member_id)
        )

        cur.execute(
            "UPDATE books SET available=0 WHERE id=?",
            (book_id,)
        )

        conn.commit()

    cur.execute(
        "SELECT * FROM books WHERE available=1"
    )
    books = cur.fetchall()

    cur.execute(
        "SELECT * FROM members"
    )
    members = cur.fetchall()

    conn.close()

    return render_template(
        "issue.html",
        books=books,
        members=members
    )


@app.route("/return/<int:book_id>")
def return_book(book_id):

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute(
        "UPDATE books SET available=1 WHERE id=?",
        (book_id,)
    )

    cur.execute(
        "DELETE FROM issues WHERE book_id=?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/books")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)