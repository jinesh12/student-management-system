"""
Validation utilities and seed data for Student Management System
"""

import re
from database import db_manager as db


# ──────────────────────────── Validators ─────────────────────────────────────

def validate_email(email: str) -> bool:
    pattern = r"^[\w\.\-]+@[\w\.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    if not phone:
        return True  # Phone is optional
    return bool(re.match(r"^\+?[\d\s\-\(\)]{7,15}$", phone))


def validate_student_id(sid: str) -> bool:
    """Student IDs should be 4-12 alphanumeric chars."""
    return bool(re.match(r"^[A-Za-z0-9]{4,12}$", sid))


def validate_subject_code(code: str) -> bool:
    return bool(re.match(r"^[A-Za-z]{2,5}\d{3,4}$", code))


DEPARTMENTS = [
    "Computer Science",
    "Information Technology",
    "Electronics",
    "Mechanical Engineering",
    "Civil Engineering",
    "Business Administration",
    "Mathematics",
    "Physics",
]


def list_departments() -> list:
    return DEPARTMENTS


# ──────────────────────────── Seed data ──────────────────────────────────────

def seed_demo_data():
    """Insert sample subjects and students for demonstration."""
    subjects = [
        {"code": "CS101", "name": "Introduction to Programming",      "department": "Computer Science",       "credits": 4},
        {"code": "CS201", "name": "Data Structures & Algorithms",     "department": "Computer Science",       "credits": 4},
        {"code": "CS301", "name": "Database Management Systems",      "department": "Computer Science",       "credits": 3},
        {"code": "CS401", "name": "Operating Systems",                "department": "Computer Science",       "credits": 3},
        {"code": "IT101", "name": "Web Technologies",                 "department": "Information Technology", "credits": 3},
        {"code": "MA101", "name": "Engineering Mathematics",          "department": "Mathematics",            "credits": 4},
        {"code": "PH101", "name": "Applied Physics",                  "department": "Physics",               "credits": 3},
        {"code": "BA201", "name": "Business Communication",           "department": "Business Administration","credits": 2},
    ]
    for s in subjects:
        try:
            db.add_subject(s)
        except ValueError:
            pass  # already exists

    students = [
        {"student_id": "CS2401", "first_name": "Arjun",  "last_name": "Sharma",   "email": "arjun.sharma@example.com",  "phone": "+91 98765 43210", "department": "Computer Science",       "semester": 3, "date_of_birth": "2004-05-12", "address": "Ahmedabad, Gujarat"},
        {"student_id": "CS2402", "first_name": "Priya",  "last_name": "Patel",    "email": "priya.patel@example.com",   "phone": "+91 99887 65432", "department": "Computer Science",       "semester": 3, "date_of_birth": "2004-08-22", "address": "Surat, Gujarat"},
        {"student_id": "IT2401", "first_name": "Rohit",  "last_name": "Verma",    "email": "rohit.verma@example.com",   "phone": "+91 91234 56789", "department": "Information Technology", "semester": 2, "date_of_birth": "2004-11-03", "address": "Vadodara, Gujarat"},
        {"student_id": "CS2403", "first_name": "Sneha",  "last_name": "Gupta",    "email": "sneha.gupta@example.com",   "phone": "+91 90000 11111", "department": "Computer Science",       "semester": 4, "date_of_birth": "2003-02-14", "address": "Jaipur, Rajasthan"},
        {"student_id": "BA2401", "first_name": "Karan",  "last_name": "Mehta",    "email": "karan.mehta@example.com",   "phone": "+91 88888 22222", "department": "Business Administration","semester": 1, "date_of_birth": "2005-07-30", "address": "Mumbai, Maharashtra"},
        {"student_id": "ME2401", "first_name": "Ananya", "last_name": "Singh",    "email": "ananya.singh@example.com",  "phone": "+91 77777 33333", "department": "Mechanical Engineering", "semester": 5, "date_of_birth": "2002-09-18", "address": "Pune, Maharashtra"},
    ]
    for s in students:
        try:
            db.add_student(s)
        except ValueError:
            pass

    # Add some grades
    grade_data = [
        ("CS2401", "CS101", 88, 1), ("CS2401", "MA101", 75, 1),
        ("CS2401", "CS201", 92, 2), ("CS2401", "PH101", 68, 1),
        ("CS2402", "CS101", 95, 1), ("CS2402", "MA101", 89, 1),
        ("CS2402", "CS201", 87, 2),
        ("IT2401", "IT101", 78, 1), ("IT2401", "MA101", 82, 1),
        ("CS2403", "CS101", 72, 1), ("CS2403", "CS201", 80, 2),
        ("CS2403", "CS301", 85, 3),
    ]
    for sid, code, marks, sem in grade_data:
        try:
            db.add_or_update_grade(sid, code, marks, sem)
        except Exception:
            pass

    # Add some attendance
    att_data = [
        ("CS2401", "CS101", "Present", "2024-01-10"),
        ("CS2401", "CS101", "Present", "2024-01-12"),
        ("CS2401", "CS101", "Absent",  "2024-01-15"),
        ("CS2402", "CS101", "Present", "2024-01-10"),
        ("CS2402", "CS101", "Late",    "2024-01-12"),
        ("IT2401", "IT101", "Present", "2024-01-10"),
        ("IT2401", "IT101", "Present", "2024-01-11"),
    ]
    for sid, code, status, date in att_data:
        try:
            db.mark_attendance(sid, code, status, date)
        except Exception:
            pass
