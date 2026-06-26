from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

DB = "library.db"
UPLOAD_FOLDER = 'static/uploads/books'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # Create Books Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        available INTEGER DEFAULT 1,
        cover_image TEXT DEFAULT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Create Members Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS members(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Create Issues Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS issues(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        member_id INTEGER,
        issue_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        return_date TIMESTAMP DEFAULT NULL
    )
    """)

    # Create Users Table for Authentication
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Add cover_image column to books if it doesn't exist
    cur.execute("PRAGMA table_info(books)")
    columns = [column[1] for column in cur.fetchall()]
    if 'cover_image' not in columns:
        cur.execute("ALTER TABLE books ADD COLUMN cover_image TEXT DEFAULT NULL")
    
    if 'created_at' not in columns:
        cur.execute("ALTER TABLE books ADD COLUMN created_at TIMESTAMP DEFAULT NULL")
        cur.execute("UPDATE books SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")

    # Add created_at to members if it doesn't exist
    cur.execute("PRAGMA table_info(members)")
    columns = [column[1] for column in cur.fetchall()]
    if 'created_at' not in columns:
        cur.execute("ALTER TABLE members ADD COLUMN created_at TIMESTAMP DEFAULT NULL")
        cur.execute("UPDATE members SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")

    # Add return_date to issues if it doesn't exist
    cur.execute("PRAGMA table_info(issues)")
    columns = [column[1] for column in cur.fetchall()]
    if 'return_date' not in columns:
        cur.execute("ALTER TABLE issues ADD COLUMN return_date TIMESTAMP DEFAULT NULL")

    # Add Sample Books (only if table is empty)
    cur.execute("SELECT COUNT(*) FROM books")
    if cur.fetchone()[0] == 0:
        books = [
            ("Python Crash Course", "Eric Matthes"),
            ("Clean Code", "Robert Martin"),
            ("Java Programming", "Herbert Schildt"),
            ("Data Structures", "Seymour Lipschutz"),
            ("Computer Networks", "Andrew Tanenbaum")
        ]

        cur.executemany(
            "INSERT INTO books(title, author) VALUES (?, ?)",
            books
        )

    # Add Sample Members (only if table is empty)
    cur.execute("SELECT COUNT(*) FROM members")
    if cur.fetchone()[0] == 0:
        members = [
            ("Ishwari", "ishwari@gmail.com"),
            ("Aadish", "aadish@gmail.com"),
            ("Rahul", "rahul@gmail.com")
        ]

        cur.executemany(
            "INSERT INTO members(name, email) VALUES (?, ?)",
            members
        )

    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        conn.close()
        
        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid username or password")
    
    return render_template('login.html')


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if password != confirm_password:
            return render_template('register.html', error="Passwords do not match")
        
        password_hash = generate_password_hash(password)
        
        try:
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users(username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error="Username or email already exists")
    
    return render_template('register.html')


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('home'))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM books")
    total_books = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM members")
    total_members = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM books WHERE available=0")
    issued_books = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM books WHERE available=1")
    available_books = cur.fetchone()[0]

    # Get monthly issue trends
    cur.execute("""
        SELECT strftime('%Y-%m', issue_date) as month, COUNT(*) as count
        FROM issues
        GROUP BY month
        ORDER BY month DESC
        LIMIT 6
    """)
    monthly_trends = cur.fetchall()

    # Get most issued books
    cur.execute("""
        SELECT b.id, b.title, b.cover_image, COUNT(i.book_id) as issue_count
        FROM books b
        LEFT JOIN issues i ON b.id = i.book_id
        GROUP BY b.id
        ORDER BY issue_count DESC
        LIMIT 5
    """)
    most_issued = cur.fetchall()

    # Get recent activity
    cur.execute("""
        SELECT 'issue' as type, b.title as item, m.name as member, i.issue_date as date
        FROM issues i
        JOIN books b ON i.book_id = b.id
        JOIN members m ON i.member_id = m.id
        WHERE i.return_date IS NULL
        ORDER BY i.issue_date DESC
        LIMIT 5
    """)
    recent_issues = cur.fetchall()

    cur.execute("""
        SELECT 'return' as type, b.title as item, m.name as member, i.return_date as date
        FROM issues i
        JOIN books b ON i.book_id = b.id
        JOIN members m ON i.member_id = m.id
        WHERE i.return_date IS NOT NULL
        ORDER BY i.return_date DESC
        LIMIT 5
    """)
    recent_returns = cur.fetchall()

    cur.execute("""
        SELECT 'member' as type, name as item, email as member, created_at as date
        FROM members
        ORDER BY created_at DESC
        LIMIT 5
    """)
    recent_members = cur.fetchall()

    conn.close()

    # Combine and sort recent activities
    recent_activity = []
    for activity in recent_issues:
        recent_activity.append(('issue', activity[1], activity[2], activity[3]))
    for activity in recent_returns:
        recent_activity.append(('return', activity[1], activity[2], activity[3]))
    for activity in recent_members:
        recent_activity.append(('member', activity[1], activity[2], activity[3]))
    
    recent_activity.sort(key=lambda x: x[3] if x[3] else '', reverse=True)
    recent_activity = recent_activity[:10]

    # Demo data fallbacks
    is_demo = False
    if not monthly_trends:
        monthly_trends = [
            ('2024-01', 12),
            ('2024-02', 18),
            ('2024-03', 25),
            ('2024-04', 20),
            ('2024-05', 32),
            ('2024-06', 28)
        ]
        is_demo = True

    if not most_issued or all(item[3] == 0 for item in most_issued):
        most_issued = [
            (1, 'Python Crash Course', None, 23),
            (2, 'Clean Code', None, 18),
            (3, 'Java Programming', None, 15),
            (4, 'Data Structures', None, 12),
            (5, 'Computer Networks', None, 10)
        ]
        is_demo = True

    if not recent_activity:
        recent_activity = [
            ('issue', 'Python Crash Course', 'Ishwari', '2024-06-25 10:30'),
            ('return', 'Clean Code', 'Aadish', '2024-06-25 09:15'),
            ('member', 'Rahul', 'rahul@gmail.com', '2024-06-24 16:45'),
            ('issue', 'Data Structures', 'Ishwari', '2024-06-24 14:20'),
            ('return', 'Java Programming', 'Aadish', '2024-06-24 11:00'),
            ('issue', 'Computer Networks', 'Rahul', '2024-06-23 15:30'),
            ('member', 'Aadish', 'aadish@gmail.com', '2024-06-23 10:00'),
            ('issue', 'Clean Code', 'Rahul', '2024-06-22 14:45'),
            ('return', 'Python Crash Course', 'Ishwari', '2024-06-22 09:30'),
            ('member', 'Ishwari', 'ishwari@gmail.com', '2024-06-21 16:00')
        ]
        is_demo = True

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_members=total_members,
        issued_books=issued_books,
        available_books=available_books,
        monthly_trends=monthly_trends,
        most_issued=most_issued,
        recent_activity=recent_activity,
        is_demo=is_demo
    )


@app.route("/api/statistics")
@login_required
def api_statistics():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM books")
    total_books = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM members")
    total_members = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM books WHERE available=0")
    issued_books = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM books WHERE available=1")
    available_books = cur.fetchone()[0]

    conn.close()

    return {
        'total_books': total_books,
        'total_members': total_members,
        'issued_books': issued_books,
        'available_books': available_books
    }


@app.route("/books", methods=["GET", "POST"])
@login_required
def books():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        
        # Handle file upload
        cover_image = None
        if 'cover' in request.files:
            file = request.files['cover']
            if file and allowed_file(file.filename):
                # Create upload directory if it doesn't exist
                if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])
                
                filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                cover_image = f"uploads/books/{filename}"

        cur.execute(
            "INSERT INTO books(title, author, cover_image) VALUES (?, ?, ?)",
            (title, author, cover_image)
        )

        conn.commit()

    search = request.args.get("search", "")

    if search:
        cur.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
            (f"%{search}%", f"%{search}%")
        )
    else:
        cur.execute("SELECT * FROM books")

    books = cur.fetchall()

    conn.close()

    return render_template(
        "books.html",
        books=books
    )


@app.route("/api/search")
@login_required
def api_search():
    query = request.args.get("q", "")
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    
    if query:
        cur.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
            (f"%{query}%", f"%{query}%")
        )
    else:
        cur.execute("SELECT * FROM books")
    
    books = cur.fetchall()
    conn.close()
    
    books_list = []
    for book in books:
        books_list.append({
            'id': book[0],
            'title': book[1],
            'author': book[2],
            'available': book[3],
            'cover_image': book[4] if len(book) > 4 else None
        })
    
    return {'books': books_list}


@app.route("/members", methods=["GET", "POST"])
@login_required
def members():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        cur.execute(
            "INSERT INTO members(name, email) VALUES (?, ?)",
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
@login_required
def issue():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    if request.method == "POST":
        book_id = request.form["book_id"]
        member_id = request.form["member_id"]

        cur.execute(
            "INSERT INTO issues(book_id, member_id) VALUES (?, ?)",
            (book_id, member_id)
        )

        cur.execute(
            "UPDATE books SET available = 0 WHERE id = ?",
            (book_id,)
        )

        conn.commit()

    cur.execute("SELECT * FROM books WHERE available = 1")
    books = cur.fetchall()

    cur.execute("SELECT * FROM members")
    members = cur.fetchall()

    conn.close()

    return render_template(
        "issue.html",
        books=books,
        members=members
    )


@app.route("/return/<int:book_id>")
@login_required
def return_book(book_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute(
        "UPDATE books SET available = 1 WHERE id = ?",
        (book_id,)
    )

    cur.execute(
        "UPDATE issues SET return_date = CURRENT_TIMESTAMP WHERE book_id = ? AND return_date IS NULL",
        (book_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('books'))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)