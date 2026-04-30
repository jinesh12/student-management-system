"""
Database Manager for Student Management System
Handles all SQLite database operations
"""

import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "students.db")


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enables column access by name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create all required tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT UNIQUE NOT NULL,
            first_name  TEXT NOT NULL,
            last_name   TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL,
            phone       TEXT,
            department  TEXT NOT NULL,
            semester    INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8),
            date_of_birth TEXT,
            address     TEXT,
            enrolled_on TEXT DEFAULT (DATE('now')),
            is_active   INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS subjects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT UNIQUE NOT NULL,
            name        TEXT NOT NULL,
            department  TEXT NOT NULL,
            credits     INTEGER NOT NULL DEFAULT 3
        );

        CREATE TABLE IF NOT EXISTS grades (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
            marks       REAL NOT NULL CHECK(marks BETWEEN 0 AND 100),
            grade       TEXT,
            semester    INTEGER NOT NULL,
            exam_date   TEXT DEFAULT (DATE('now')),
            UNIQUE(student_id, subject_id, semester)
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
            date        TEXT NOT NULL DEFAULT (DATE('now')),
            status      TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
            UNIQUE(student_id, subject_id, date)
        );
    """)

    conn.commit()
    conn.close()


# ─────────────────────────── STUDENT CRUD ────────────────────────────────────

def add_student(data: dict) -> bool:
    """Insert a new student record. Returns True on success."""
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO students
                (student_id, first_name, last_name, email, phone, department,
                 semester, date_of_birth, address)
            VALUES
                (:student_id, :first_name, :last_name, :email, :phone,
                 :department, :semester, :date_of_birth, :address)
        """, data)
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        raise ValueError(str(e))
    finally:
        conn.close()


def get_all_students(active_only: bool = True) -> list:
    """Fetch all student records."""
    conn = get_connection()
    query = "SELECT * FROM students"
    if active_only:
        query += " WHERE is_active = 1"
    query += " ORDER BY last_name, first_name"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_student_by_id(student_id: str):
    """Fetch a student by their student_id string."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM students WHERE student_id = ?", (student_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_student(student_id: str, updates: dict) -> bool:
    """Update mutable student fields."""
    allowed = {"first_name", "last_name", "email", "phone",
               "department", "semester", "address"}
    updates = {k: v for k, v in updates.items() if k in allowed}
    if not updates:
        return False
    fields = ", ".join(f"{k} = :{k}" for k in updates)
    updates["student_id"] = student_id
    conn = get_connection()
    try:
        cur = conn.execute(
            f"UPDATE students SET {fields} WHERE student_id = :student_id", updates
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_student(student_id: str, soft: bool = True) -> bool:
    """Soft-delete (deactivate) or hard-delete a student."""
    conn = get_connection()
    try:
        if soft:
            cur = conn.execute(
                "UPDATE students SET is_active = 0 WHERE student_id = ?", (student_id,)
            )
        else:
            cur = conn.execute(
                "DELETE FROM students WHERE student_id = ?", (student_id,)
            )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def search_students(query: str) -> list:
    """Search students by name, ID, email, or department."""
    conn = get_connection()
    like = f"%{query}%"
    rows = conn.execute("""
        SELECT * FROM students
        WHERE is_active = 1 AND (
            first_name LIKE ? OR last_name LIKE ? OR
            student_id LIKE ? OR email LIKE ? OR department LIKE ?
        )
        ORDER BY last_name, first_name
    """, (like, like, like, like, like)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────── SUBJECT CRUD ────────────────────────────────────

def add_subject(data: dict) -> bool:
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO subjects (code, name, department, credits)
            VALUES (:code, :name, :department, :credits)
        """, data)
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        raise ValueError(str(e))
    finally:
        conn.close()


def get_all_subjects() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM subjects ORDER BY department, name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_subject_by_code(code: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM subjects WHERE code = ?", (code.upper(),)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ─────────────────────────── GRADES ──────────────────────────────────────────

def add_or_update_grade(student_id: str, subject_code: str,
                        marks: float, semester: int) -> bool:
    student = get_student_by_id(student_id)
    subject = get_subject_by_code(subject_code)
    if not student or not subject:
        raise ValueError("Student or subject not found.")

    grade = _marks_to_grade(marks)
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO grades (student_id, subject_id, marks, grade, semester)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(student_id, subject_id, semester)
            DO UPDATE SET marks = excluded.marks, grade = excluded.grade
        """, (student["id"], subject["id"], marks, grade, semester))
        conn.commit()
        return True
    finally:
        conn.close()


def get_student_grades(student_id: str) -> list:
    student = get_student_by_id(student_id)
    if not student:
        return []
    conn = get_connection()
    rows = conn.execute("""
        SELECT s.name AS subject, s.code, s.credits,
               g.marks, g.grade, g.semester, g.exam_date
        FROM grades g
        JOIN subjects s ON s.id = g.subject_id
        WHERE g.student_id = ?
        ORDER BY g.semester, s.name
    """, (student["id"],)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_student_gpa(student_id: str) -> float:
    grades = get_student_grades(student_id)
    if not grades:
        return 0.0
    total_points = sum(_grade_to_points(g["grade"]) * g["credits"] for g in grades)
    total_credits = sum(g["credits"] for g in grades)
    return round(total_points / total_credits, 2) if total_credits else 0.0


# ─────────────────────────── ATTENDANCE ──────────────────────────────────────

def mark_attendance(student_id: str, subject_code: str,
                    status: str, date: str = None) -> bool:
    student = get_student_by_id(student_id)
    subject = get_subject_by_code(subject_code)
    if not student or not subject:
        raise ValueError("Student or subject not found.")
    if status not in ("Present", "Absent", "Late"):
        raise ValueError("Status must be Present, Absent, or Late.")

    date = date or datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO attendance (student_id, subject_id, date, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(student_id, subject_id, date)
            DO UPDATE SET status = excluded.status
        """, (student["id"], subject["id"], date, status))
        conn.commit()
        return True
    finally:
        conn.close()


def get_student_attendance(student_id: str, subject_code: str = None) -> list:
    student = get_student_by_id(student_id)
    if not student:
        return []
    conn = get_connection()
    if subject_code:
        subject = get_subject_by_code(subject_code)
        if not subject:
            return []
        rows = conn.execute("""
            SELECT s.name AS subject, s.code, a.date, a.status
            FROM attendance a
            JOIN subjects s ON s.id = a.subject_id
            WHERE a.student_id = ? AND a.subject_id = ?
            ORDER BY a.date DESC
        """, (student["id"], subject["id"])).fetchall()
    else:
        rows = conn.execute("""
            SELECT s.name AS subject, s.code, a.date, a.status
            FROM attendance a
            JOIN subjects s ON s.id = a.subject_id
            WHERE a.student_id = ?
            ORDER BY s.name, a.date DESC
        """, (student["id"],)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_attendance_percentage(student_id: str, subject_code: str) -> float:
    records = get_student_attendance(student_id, subject_code)
    if not records:
        return 0.0
    present = sum(1 for r in records if r["status"] in ("Present", "Late"))
    return round(present / len(records) * 100, 1)


# ─────────────────────────── REPORTS ─────────────────────────────────────────

def get_department_stats() -> list:
    conn = get_connection()
    rows = conn.execute("""
        SELECT department,
               COUNT(*) AS total_students,
               AVG(semester) AS avg_semester
        FROM students WHERE is_active = 1
        GROUP BY department
        ORDER BY department
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_top_students(limit: int = 10) -> list:
    """Return top students ranked by GPA."""
    students = get_all_students()
    ranked = []
    for s in students:
        gpa = get_student_gpa(s["student_id"])
        if gpa > 0:
            ranked.append({**s, "gpa": gpa})
    ranked.sort(key=lambda x: x["gpa"], reverse=True)
    return ranked[:limit]


# ─────────────────────────── HELPERS ─────────────────────────────────────────

def _marks_to_grade(marks: float) -> str:
    if marks >= 90: return "A+"
    if marks >= 80: return "A"
    if marks >= 70: return "B+"
    if marks >= 60: return "B"
    if marks >= 50: return "C"
    if marks >= 40: return "D"
    return "F"


def _grade_to_points(grade: str) -> float:
    return {"A+": 4.0, "A": 3.7, "B+": 3.3, "B": 3.0,
            "C": 2.0, "D": 1.0, "F": 0.0}.get(grade, 0.0)
