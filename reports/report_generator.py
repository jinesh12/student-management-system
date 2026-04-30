"""
Report Generator for Student Management System
Exports data to CSV files
"""

import csv
import os
from datetime import datetime
from database import db_manager as db


REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports_output")


def _ensure_dir():
    os.makedirs(REPORTS_DIR, exist_ok=True)


def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def export_all_students() -> str:
    """Export all active students to CSV."""
    _ensure_dir()
    students = db.get_all_students()
    if not students:
        return None

    path = os.path.join(REPORTS_DIR, f"all_students_{_timestamp()}.csv")
    fields = ["student_id", "first_name", "last_name", "email",
              "phone", "department", "semester", "enrolled_on"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(students)

    return path


def export_student_grades(student_id: str) -> str:
    """Export a student's grades to CSV."""
    _ensure_dir()
    student = db.get_student_by_id(student_id)
    if not student:
        return None

    grades = db.get_student_grades(student_id)
    gpa = db.get_student_gpa(student_id)

    path = os.path.join(REPORTS_DIR, f"grades_{student_id}_{_timestamp()}.csv")
    fields = ["subject", "code", "credits", "marks", "grade", "semester", "exam_date"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(grades)
        f.write(f"\nGPA,{gpa}\n")

    return path


def export_department_report() -> str:
    """Export department-wise statistics."""
    _ensure_dir()
    stats = db.get_department_stats()
    if not stats:
        return None

    path = os.path.join(REPORTS_DIR, f"department_report_{_timestamp()}.csv")
    fields = ["department", "total_students", "avg_semester"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(stats)

    return path


def export_top_students(limit: int = 10) -> str:
    """Export top students ranked by GPA."""
    _ensure_dir()
    top = db.get_top_students(limit)
    if not top:
        return None

    path = os.path.join(REPORTS_DIR, f"top_students_{_timestamp()}.csv")
    fields = ["student_id", "first_name", "last_name", "department", "semester", "gpa"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(top)

    return path
