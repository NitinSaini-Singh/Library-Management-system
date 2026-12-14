from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database Connection
def get_db_connection():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create Database Tables
def create_tables():

    conn = get_db_connection()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_name TEXT NOT NULL,
        author TEXT NOT NULL,
        quantity INTEGER NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll_no TEXT NOT NULL,
        course TEXT NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        book_id INTEGER,
        issue_date TEXT,
        return_date TEXT,
        status TEXT DEFAULT 'Issued'
    )
    """)

    conn.commit()
    conn.close()


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# BOOK MANAGEMENT
@app.route('/books', methods=['GET', 'POST'])
def books():

    conn = get_db_connection()

    if request.method == 'POST':

        book_name = request.form['book_name']
        author = request.form['author']
        quantity = request.form['quantity']

        conn.execute("""
        INSERT INTO books (book_name, author, quantity)
        VALUES (?, ?, ?)
        """, (book_name, author, quantity))

        conn.commit()

    all_books = conn.execute(
        "SELECT * FROM books"
    ).fetchall()

    conn.close()

    return render_template('books.html', books=all_books)


# EDIT BOOK
@app.route('/edit_book/<int:id>', methods=['GET', 'POST'])
def edit_book(id):

    conn = get_db_connection()

    book = conn.execute(
        "SELECT * FROM books WHERE id=?", (id,)
    ).fetchone()

    if book is None:
        conn.close()
        return "Book not found", 404

    if request.method == 'POST':

        book_name = request.form['book_name']
        author = request.form['author']
        quantity = request.form['quantity']

        conn.execute("""
        UPDATE books
        SET book_name=?, author=?, quantity=?
        WHERE id=?
        """, (book_name, author, quantity, id))

        conn.commit()
        conn.close()

        return redirect('/books')

    conn.close()

    return render_template('edit_book.html', book=book)


# DELETE BOOK
@app.route('/delete_book/<int:id>', methods=['POST'])
def delete_book(id):

    conn = get_db_connection()

    issue = conn.execute(
        "SELECT id FROM issues WHERE book_id=?",
        (id,)
    ).fetchone()

    if issue:
        conn.close()
        return "Cannot delete a book with issue history."

    conn.execute(
        "DELETE FROM books WHERE id=?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/books')


# STUDENT MANAGEMENT
@app.route('/students', methods=['GET', 'POST'])
def students():

    conn = get_db_connection()

    if request.method == 'POST':

        name = request.form['name']
        roll_no = request.form['roll_no']
        course = request.form['course']

        conn.execute("""
        INSERT INTO students (name, roll_no, course)
        VALUES (?, ?, ?)
        """, (name, roll_no, course))

        conn.commit()

    all_students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()

    conn.close()

    return render_template(
        'students.html',
        students=all_students
    )


# EDIT STUDENT
@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    if request.method == 'POST':

        name = request.form['name']
        roll_no = request.form['roll_no']
        course = request.form['course']

        conn.execute("""
        UPDATE students
        SET name=?, roll_no=?, course=?
        WHERE id=?
        """, (name, roll_no, course, id))

        conn.commit()
        conn.close()

        return redirect('/students')

    conn.close()

    return render_template(
        'edit_student.html',
        student=student
    )


# DELETE STUDENT
@app.route('/delete_student/<int:id>', methods=['POST'])
def delete_student(id):

    conn = get_db_connection()

    issue = conn.execute(
        "SELECT id FROM issues WHERE student_id=?",
        (id,)
    ).fetchone()

    if issue:
        conn.close()
        return "Cannot delete student with issue history."

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/students')


# ISSUE BOOK
@app.route('/issue', methods=['GET', 'POST'])
def issue():

    conn = get_db_connection()

    if request.method == 'POST':

        student_id = request.form['student_id']
        book_id = request.form['book_id']
        issue_date = request.form['issue_date']
        return_date = request.form['return_date']

        book = conn.execute(
            "SELECT quantity FROM books WHERE id=?",
            (book_id,)
        ).fetchone()

        student = conn.execute(
            "SELECT id FROM students WHERE id=?",
            (student_id,)
        ).fetchone()

        if book and student and book['quantity'] > 0:

            conn.execute("""
            INSERT INTO issues
            (student_id, book_id, issue_date, return_date)
            VALUES (?, ?, ?, ?)
            """, (student_id, book_id, issue_date, return_date))

            conn.execute("""
            UPDATE books
            SET quantity=quantity-1
            WHERE id=?
            """, (book_id,))

            conn.commit()

    students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()

    available_books = conn.execute(
        "SELECT * FROM books WHERE quantity > 0"
    ).fetchall()

    conn.close()

    return render_template(
        'issue.html',
        students=students,
        books=available_books
    )


# VIEW ISSUE RECORDS
@app.route('/records')
def records():

    conn = get_db_connection()

    all_records = conn.execute("""
    SELECT
        issues.id,
        students.name AS student_name,
        books.book_name,
        issues.issue_date,
        issues.return_date,
        issues.status

    FROM issues

    JOIN students
    ON issues.student_id=students.id

    JOIN books
    ON issues.book_id=books.id
    """).fetchall()

    conn.close()

    return render_template(
        'records.html',
        records=all_records
    )


# RETURN BOOK
@app.route('/return_book/<int:issue_id>', methods=['POST'])
def return_book(issue_id):

    conn = get_db_connection()

    issue = conn.execute(
        "SELECT * FROM issues WHERE id=?",
        (issue_id,)
    ).fetchone()

    if issue and issue['status'] == 'Issued':

        conn.execute("""
        UPDATE issues
        SET status='Returned'
        WHERE id=?
        """, (issue_id,))

        conn.execute("""
        UPDATE books
        SET quantity=quantity+1
        WHERE id=?
        """, (issue['book_id'],))

        conn.commit()

    conn.close()

    return redirect('/records')


# RUN PROJECT
if __name__ == '__main__':

    create_tables()

    app.run(debug=True)