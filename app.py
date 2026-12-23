from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from functools import wraps
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"
DB = Path(__file__).with_name("hostel.db")

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, roll_no TEXT UNIQUE NOT NULL,
            department TEXT, phone TEXT, guardian_phone TEXT,
            room_id INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        );
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT UNIQUE NOT NULL, capacity INTEGER NOT NULL,
            occupied INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'Available'
        );
        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL, amount REAL NOT NULL,
            month TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Unpaid',
            paid_on TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL, subject TEXT NOT NULL,
            details TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending',
            submitted_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL, date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(student_id, date),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """)
        if con.execute("SELECT COUNT(*) FROM rooms").fetchone()[0] == 0:
            con.executemany("INSERT INTO rooms(room_no,capacity) VALUES (?,?)",
                            [("A-01", 2), ("A-02", 2), ("B-01", 3), ("B-02", 3)])
        con.commit()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    if not session.get("admin"):
        return redirect(url_for("login"))
    with connect() as con:
        stats = {
            "students": con.execute("SELECT COUNT(*) FROM students").fetchone()[0],
            "rooms": con.execute("SELECT COUNT(*) FROM rooms").fetchone()[0],
            "fees": con.execute("SELECT COUNT(*) FROM fees WHERE status='Unpaid'").fetchone()[0],
            "complaints": con.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'").fetchone()[0]
        }
    return render_template("dashboard.html", stats=stats)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # Demo credentials. Replace with hashed database credentials for real deployment.
        if request.form.get("username") == "admin" and request.form.get("password") == "admin123":
            session["admin"] = True
            return redirect(url_for("home"))
        flash("Incorrect username or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    with connect() as con:
        if request.method == "POST":
            try:
                con.execute("""INSERT INTO students(name,roll_no,department,phone,guardian_phone,room_id)
                               VALUES(?,?,?,?,?,?)""",
                            (request.form["name"], request.form["roll_no"],
                             request.form.get("department"), request.form.get("phone"),
                             request.form.get("guardian_phone"),
                             request.form.get("room_id") or None))
                if request.form.get("room_id"):
                    con.execute("UPDATE rooms SET occupied=occupied+1 WHERE id=?",
                                (request.form["room_id"],))
                    con.execute("""UPDATE rooms SET status=CASE WHEN occupied>=capacity
                                   THEN 'Full' ELSE 'Available' END WHERE id=?""",
                                (request.form["room_id"],))
                con.commit()
                flash("Student added successfully.")
            except sqlite3.IntegrityError:
                flash("Roll number must be unique. Check the room selection too.")
            return redirect(url_for("students"))
        rows = con.execute("""SELECT s.*, r.room_no FROM students s
                              LEFT JOIN rooms r ON s.room_id=r.id ORDER BY s.id DESC""").fetchall()
        rooms = con.execute("SELECT * FROM rooms WHERE occupied < capacity ORDER BY room_no").fetchall()
    return render_template("students.html", students=rows, rooms=rooms)

@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    with connect() as con:
        row = con.execute("SELECT room_id FROM students WHERE id=?", (student_id,)).fetchone()
        if row:
            con.execute("DELETE FROM students WHERE id=?", (student_id,))
            if row["room_id"]:
                con.execute("UPDATE rooms SET occupied=MAX(0,occupied-1) WHERE id=?", (row["room_id"],))
                con.execute("""UPDATE rooms SET status=CASE WHEN occupied>=capacity
                               THEN 'Full' ELSE 'Available' END WHERE id=?""", (row["room_id"],))
            con.commit()
    flash("Student record deleted.")
    return redirect(url_for("students"))

@app.route("/rooms", methods=["GET", "POST"])
@login_required
def rooms():
    with connect() as con:
        if request.method == "POST":
            try:
                con.execute("INSERT INTO rooms(room_no,capacity) VALUES (?,?)",
                            (request.form["room_no"], int(request.form["capacity"])))
                con.commit()
                flash("Room added.")
            except (sqlite3.IntegrityError, ValueError):
                flash("Room number must be unique and capacity must be a number.")
            return redirect(url_for("rooms"))
        rows = con.execute("SELECT * FROM rooms ORDER BY room_no").fetchall()
    return render_template("rooms.html", rooms=rows)

@app.route("/fees", methods=["GET", "POST"])
@login_required
def fees():
    with connect() as con:
        if request.method == "POST":
            con.execute("INSERT INTO fees(student_id,amount,month,status) VALUES (?,?,?,'Unpaid')",
                        (request.form["student_id"], request.form["amount"], request.form["month"]))
            con.commit()
            flash("Fee record created.")
            return redirect(url_for("fees"))
        rows = con.execute("""SELECT f.*,s.name,s.roll_no FROM fees f
                              JOIN students s ON f.student_id=s.id ORDER BY f.id DESC""").fetchall()
        students_list = con.execute("SELECT id,name,roll_no FROM students ORDER BY name").fetchall()
    return render_template("fees.html", fees=rows, students=students_list)

@app.route("/fees/pay/<int:fee_id>", methods=["POST"])
@login_required
def pay_fee(fee_id):
    with connect() as con:
        con.execute("UPDATE fees SET status='Paid', paid_on=date('now') WHERE id=?", (fee_id,))
        con.commit()
    flash("Fee marked as paid.")
    return redirect(url_for("fees"))

@app.route("/complaints", methods=["GET", "POST"])
@login_required
def complaints():
    with connect() as con:
        if request.method == "POST":
            con.execute("INSERT INTO complaints(student_id,subject,details) VALUES (?,?,?)",
                        (request.form["student_id"], request.form["subject"], request.form["details"]))
            con.commit()
            flash("Complaint submitted.")
            return redirect(url_for("complaints"))
        rows = con.execute("""SELECT c.*,s.name,s.roll_no FROM complaints c
                              JOIN students s ON c.student_id=s.id ORDER BY c.id DESC""").fetchall()
        students_list = con.execute("SELECT id,name,roll_no FROM students ORDER BY name").fetchall()
    return render_template("complaints.html", complaints=rows, students=students_list)

@app.route("/complaints/resolve/<int:complaint_id>", methods=["POST"])
@login_required
def resolve_complaint(complaint_id):
    with connect() as con:
        con.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (complaint_id,))
        con.commit()
    flash("Complaint marked as resolved.")
    return redirect(url_for("complaints"))

@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    with connect() as con:
        if request.method == "POST":
            try:
                con.execute("""INSERT INTO attendance(student_id,date,status) VALUES (?,?,?)
                               ON CONFLICT(student_id,date) DO UPDATE SET status=excluded.status""",
                            (request.form["student_id"], request.form["date"], request.form["status"]))
                con.commit()
                flash("Attendance saved.")
            except sqlite3.IntegrityError:
                flash("Please select a valid student.")
            return redirect(url_for("attendance"))
        rows = con.execute("""SELECT a.*,s.name,s.roll_no FROM attendance a
                              JOIN students s ON a.student_id=s.id
                              ORDER BY a.date DESC,a.id DESC""").fetchall()
        students_list = con.execute("SELECT id,name,roll_no FROM students ORDER BY name").fetchall()
    return render_template("attendance.html", records=rows, students=students_list)

init_db()

if __name__ == "__main__":
    app.run(debug=True)
