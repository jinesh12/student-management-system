"""
Unit Tests for Student Management System
Run: python -m pytest tests/ -v
"""

import sys
import os
import sqlite3
import tempfile
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database.db_manager as db
from database.db_manager import initialize_database

# Temporary DB file reused across all tests in a session
_TMP_DB = tempfile.mktemp(suffix=".db")
db.DB_PATH = _TMP_DB


@pytest.fixture(autouse=True)
def setup_db():
    """Drop and recreate all tables before each test for isolation."""
    conn = sqlite3.connect(db.DB_PATH)
    conn.executescript("""
        PRAGMA foreign_keys = OFF;
        DROP TABLE IF EXISTS attendance;
        DROP TABLE IF EXISTS grades;
        DROP TABLE IF EXISTS subjects;
        DROP TABLE IF EXISTS students;
        PRAGMA foreign_keys = ON;
    """)
    conn.commit()
    conn.close()
    initialize_database()


# ─── Student Tests ────────────────────────────────────────────────

class TestStudents:
    STUDENT = {
        "student_id": "CS001",
        "first_name": "Test",
        "last_name": "User",
        "email": "test@example.com",
        "phone": "1234567890",
        "department": "Computer Science",
        "semester": 2,
        "date_of_birth": "2003-01-01",
        "address": "Test City",
    }

    def test_add_student(self):
        assert db.add_student(self.STUDENT) is True

    def test_get_student_by_id(self):
        db.add_student(self.STUDENT)
        s = db.get_student_by_id("CS001")
        assert s is not None
        assert s["first_name"] == "Test"

    def test_get_all_students(self):
        db.add_student(self.STUDENT)
        students = db.get_all_students()
        assert len(students) == 1

    def test_duplicate_student_id_raises(self):
        db.add_student(self.STUDENT)
        with pytest.raises(ValueError):
            db.add_student(self.STUDENT)

    def test_update_student(self):
        db.add_student(self.STUDENT)
        result = db.update_student("CS001", {"first_name": "Updated"})
        assert result is True
        s = db.get_student_by_id("CS001")
        assert s["first_name"] == "Updated"

    def test_soft_delete_student(self):
        db.add_student(self.STUDENT)
        db.delete_student("CS001", soft=True)
        students = db.get_all_students(active_only=True)
        assert len(students) == 0

    def test_search_students(self):
        db.add_student(self.STUDENT)
        results = db.search_students("Test")
        assert len(results) == 1

    def test_nonexistent_student(self):
        assert db.get_student_by_id("NOTEXIST") is None


# ─── Subject Tests ────────────────────────────────────────────────

class TestSubjects:
    SUBJECT = {"code": "CS101", "name": "Intro to CS", "department": "Computer Science", "credits": 3}

    def test_add_subject(self):
        assert db.add_subject(self.SUBJECT) is True

    def test_get_subject_by_code(self):
        db.add_subject(self.SUBJECT)
        s = db.get_subject_by_code("CS101")
        assert s["name"] == "Intro to CS"

    def test_duplicate_subject_raises(self):
        db.add_subject(self.SUBJECT)
        with pytest.raises(ValueError):
            db.add_subject(self.SUBJECT)


# ─── Grade Tests ─────────────────────────────────────────────────

class TestGrades:
    def setup_method(self):
        self.student = {
            "student_id": "CS001", "first_name": "Jane", "last_name": "Doe",
            "email": "jane@x.com", "phone": None, "department": "CS",
            "semester": 1, "date_of_birth": None, "address": None,
        }
        self.subject = {"code": "CS101", "name": "Intro", "department": "CS", "credits": 3}
        db.add_student(self.student)
        db.add_subject(self.subject)

    def test_add_grade(self):
        db.add_or_update_grade("CS001", "CS101", 85, 1)
        grades = db.get_student_grades("CS001")
        assert len(grades) == 1
        assert grades[0]["marks"] == 85

    def test_grade_letter(self):
        db.add_or_update_grade("CS001", "CS101", 92, 1)
        grades = db.get_student_grades("CS001")
        assert grades[0]["grade"] == "A+"

    def test_update_grade(self):
        db.add_or_update_grade("CS001", "CS101", 70, 1)
        db.add_or_update_grade("CS001", "CS101", 90, 1)
        grades = db.get_student_grades("CS001")
        assert grades[0]["marks"] == 90

    def test_gpa_calculation(self):
        db.add_or_update_grade("CS001", "CS101", 90, 1)  # A+ = 4.0
        gpa = db.get_student_gpa("CS001")
        assert gpa == 4.0

    def test_no_grades_gpa(self):
        assert db.get_student_gpa("CS001") == 0.0


# ─── Attendance Tests ─────────────────────────────────────────────

class TestAttendance:
    def setup_method(self):
        student = {
            "student_id": "CS001", "first_name": "Jane", "last_name": "Doe",
            "email": "jane@x.com", "phone": None, "department": "CS",
            "semester": 1, "date_of_birth": None, "address": None,
        }
        subject = {"code": "CS101", "name": "Intro", "department": "CS", "credits": 3}
        db.add_student(student)
        db.add_subject(subject)

    def test_mark_present(self):
        db.mark_attendance("CS001", "CS101", "Present", "2024-01-10")
        records = db.get_student_attendance("CS001", "CS101")
        assert records[0]["status"] == "Present"

    def test_mark_absent(self):
        db.mark_attendance("CS001", "CS101", "Absent", "2024-01-10")
        pct = db.get_attendance_percentage("CS001", "CS101")
        assert pct == 0.0

    def test_attendance_percentage(self):
        db.mark_attendance("CS001", "CS101", "Present", "2024-01-10")
        db.mark_attendance("CS001", "CS101", "Present", "2024-01-11")
        db.mark_attendance("CS001", "CS101", "Absent",  "2024-01-12")
        pct = db.get_attendance_percentage("CS001", "CS101")
        assert pct == pytest.approx(66.7, 0.1)

    def test_invalid_status_raises(self):
        with pytest.raises(ValueError):
            db.mark_attendance("CS001", "CS101", "Maybe", "2024-01-10")


# ─── Validator Tests ──────────────────────────────────────────────

class TestValidators:
    from utils.validators import validate_email, validate_phone, validate_student_id

    def test_valid_email(self):
        from utils.validators import validate_email
        assert validate_email("user@example.com") is True

    def test_invalid_email(self):
        from utils.validators import validate_email
        assert validate_email("not-an-email") is False

    def test_valid_student_id(self):
        from utils.validators import validate_student_id
        assert validate_student_id("CS2401") is True

    def test_short_student_id(self):
        from utils.validators import validate_student_id
        assert validate_student_id("CS") is False
