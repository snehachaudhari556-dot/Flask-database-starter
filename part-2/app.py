from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # required for flash messages

DATABASE = 'students.db'


# ------------------------
# Database helper functions
# ------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


# =========================
# CREATE - Add new student
# =========================
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        course = request.form['course'].strip()

        conn = get_db_connection()
        existing = conn.execute('SELECT * FROM students WHERE email = ?', (email,)).fetchone()
        if existing:
            flash('Email already exists! Try a different one.', 'danger')
            conn.close()
            return redirect(url_for('add_student'))
        else:
            conn.execute('INSERT INTO students (name, email, course) VALUES (?, ?, ?)',
                         (name, email, course))
            conn.commit()
            conn.close()
            flash('Student added successfully!', 'success')
            return redirect(url_for('index'))

    return render_template('add.html')


# =========================
# READ - Display all students / Search
# =========================
@app.route('/', methods=['GET'])
def index():
    search_query = request.args.get('search', '').strip()
    conn = get_db_connection()
    if search_query:
        students = conn.execute(
            "SELECT * FROM students WHERE LOWER(name) LIKE LOWER(?) ORDER BY id DESC",
            ('%' + search_query + '%',)
        ).fetchall()
    else:
        students = conn.execute('SELECT * FROM students ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', students=students, search_query=search_query)


# =========================
# UPDATE - Edit existing student
# =========================
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        course = request.form['course'].strip()

        existing = conn.execute('SELECT * FROM students WHERE email = ? AND id != ?', (email, id)).fetchone()
        if existing:
            flash('Email already exists for another student!', 'danger')
        else:
            conn.execute('UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?',
                         (name, email, course, id))
            conn.commit()
            flash('Student updated successfully!', 'success')
            # refresh student data
            student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()

    conn.close()
    return render_template('edit.html', student=student)


# =========================
# DELETE - Remove student
# =========================
@app.route('/delete/<int:id>')
def delete_student(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM students WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
