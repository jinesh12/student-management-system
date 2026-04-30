#!/usr/bin/env python3
"""
Student Management System
=========================
A command-line application to manage student records, grades,
and attendance using Python and SQLite.

Author  : Your Name
Version : 1.0.0
License : MIT
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from database.db_manager import initialize_database
from database import db_manager as db
from reports import report_generator as rg
from utils.ui import (
    console, print_banner, success, error, info, warn, section,
    show_students_table, show_student_detail, show_grades_table,
    show_attendance_table, show_subjects_table, show_dept_stats,
    show_top_students, ask, ask_int, ask_float, ask_confirm,
)
from utils.validators import (
    validate_email, validate_phone, validate_student_id,
    validate_subject_code, list_departments, seed_demo_data,
)
from rich.prompt import Prompt


# ════════════════════════════════════════════════════════════════════
#  MENU DEFINITIONS
# ════════════════════════════════════════════════════════════════════

MAIN_MENU = """
  [bold cyan]MAIN MENU[/]
  ─────────────────────────────
  [1] Student Management
  [2] Subject Management
  [3] Grades
  [4] Attendance
  [5] Reports & Analytics
  [6] Load Demo Data
  [0] Exit
"""

STUDENT_MENU = """
  [bold cyan]STUDENT MANAGEMENT[/]
  ─────────────────────────────
  [1] Add New Student
  [2] View All Students
  [3] Search Students
  [4] View Student Profile
  [5] Update Student
  [6] Delete / Deactivate Student
  [0] Back
"""

SUBJECT_MENU = """
  [bold cyan]SUBJECT MANAGEMENT[/]
  ─────────────────────────────
  [1] Add New Subject
  [2] View All Subjects
  [0] Back
"""

GRADE_MENU = """
  [bold cyan]GRADES[/]
  ─────────────────────────────
  [1] Add / Update Grade
  [2] View Student Grades
  [3] View Student GPA
  [0] Back
"""

ATTENDANCE_MENU = """
  [bold cyan]ATTENDANCE[/]
  ─────────────────────────────
  [1] Mark Attendance
  [2] View Attendance
  [3] Attendance Percentage
  [0] Back
"""

REPORT_MENU = """
  [bold cyan]REPORTS & ANALYTICS[/]
  ─────────────────────────────
  [1] Department Statistics
  [2] Top Students by GPA
  [3] Export: All Students (CSV)
  [4] Export: Student Grades (CSV)
  [5] Export: Department Report (CSV)
  [6] Export: Top Students (CSV)
  [0] Back
"""


# ════════════════════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════════════════════

def pick_menu(menu_text: str) -> str:
    console.print(menu_text)
    return Prompt.ask("  [bold white]Enter choice[/]").strip()


def pause():
    Prompt.ask("\n  [dim]Press Enter to continue[/]", default="")


# ════════════════════════════════════════════════════════════════════
#  STUDENT FLOWS
# ════════════════════════════════════════════════════════════════════

def collect_student_data(is_update: bool = False) -> dict:
    """Prompt user for student fields. Returns dict ready for DB."""
    data = {}

    if not is_update:
        while True:
            sid = ask("Student ID (4-12 alphanumeric, e.g. CS2401)")
            if validate_student_id(sid):
                data["student_id"] = sid.upper()
                break
            error("Invalid student ID. Use 4-12 alphanumeric characters.")

    data["first_name"] = ask("First Name")
    data["last_name"]  = ask("Last Name")

    while True:
        email = ask("Email")
        if validate_email(email):
            data["email"] = email
            break
        error("Invalid email address.")

    while True:
        phone = ask("Phone (optional, press Enter to skip)")
        if validate_phone(phone):
            data["phone"] = phone or None
            break
        error("Invalid phone number.")

    console.print("  [cyan]Departments:[/]")
    for i, d in enumerate(list_departments(), 1):
        console.print(f"    {i}. {d}")
    while True:
        try:
            choice = ask_int("Select department number")
            data["department"] = list_departments()[choice - 1]
            break
        except (IndexError, ValueError):
            error("Invalid choice.")

    while True:
        sem = ask_int("Semester (1-8)")
        if 1 <= sem <= 8:
            data["semester"] = sem
            break
        error("Semester must be between 1 and 8.")

    data["date_of_birth"] = ask("Date of Birth (YYYY-MM-DD, optional)") or None
    data["address"]       = ask("Address (optional)") or None

    return data


def add_student_flow():
    section("Add New Student")
    data = collect_student_data()
    try:
        db.add_student(data)
        success(f"Student '{data['first_name']} {data['last_name']}' added successfully!")
    except ValueError as e:
        error(f"Could not add student: {e}")
    pause()


def view_all_students_flow():
    section("All Students")
    students = db.get_all_students()
    show_students_table(students)
    pause()


def search_students_flow():
    section("Search Students")
    query = ask("Search (name / ID / email / department)")
    results = db.search_students(query)
    show_students_table(results)
    pause()


def view_student_profile_flow():
    section("Student Profile")
    sid = ask("Student ID")
    student = db.get_student_by_id(sid.upper())
    if not student:
        error("Student not found.")
    else:
        gpa = db.get_student_gpa(sid.upper())
        show_student_detail(student, gpa)
    pause()


def update_student_flow():
    section("Update Student")
    sid = ask("Student ID to update")
    student = db.get_student_by_id(sid.upper())
    if not student:
        error("Student not found.")
        pause()
        return

    console.print(f"\n  Updating [bold]{student['first_name']} {student['last_name']}[/]")
    info("Leave blank to keep current value.\n")

    updates = {}

    fn = ask(f"First Name [{student['first_name']}]")
    if fn: updates["first_name"] = fn

    ln = ask(f"Last Name [{student['last_name']}]")
    if ln: updates["last_name"] = ln

    email = ask(f"Email [{student['email']}]")
    if email:
        if validate_email(email):
            updates["email"] = email
        else:
            error("Invalid email — skipping.")

    phone = ask(f"Phone [{student.get('phone') or 'none'}]")
    if phone: updates["phone"] = phone

    console.print("  [cyan]Departments:[/]")
    for i, d in enumerate(list_departments(), 1):
        console.print(f"    {i}. {d}")
    dept_choice = ask(f"Department number (current: {student['department']}, Enter to skip)")
    if dept_choice:
        try:
            updates["department"] = list_departments()[int(dept_choice) - 1]
        except (IndexError, ValueError):
            error("Invalid choice — skipping.")

    sem = ask(f"Semester [{student['semester']}]")
    if sem:
        try:
            s = int(sem)
            if 1 <= s <= 8:
                updates["semester"] = s
            else:
                error("Invalid semester — skipping.")
        except ValueError:
            error("Not a number — skipping.")

    addr = ask(f"Address [{student.get('address') or 'none'}]")
    if addr: updates["address"] = addr

    if updates and ask_confirm("Save changes?"):
        if db.update_student(sid.upper(), updates):
            success("Student updated successfully!")
        else:
            error("Update failed.")
    else:
        info("No changes saved.")
    pause()


def delete_student_flow():
    section("Delete / Deactivate Student")
    sid = ask("Student ID")
    student = db.get_student_by_id(sid.upper())
    if not student:
        error("Student not found.")
        pause()
        return

    console.print(f"\n  Student: [bold]{student['first_name']} {student['last_name']}[/]")
    soft = ask_confirm("Deactivate only (recommended)? Say No to permanently delete")

    if ask_confirm(f"Confirm {'deactivate' if soft else 'DELETE'} this student?"):
        if db.delete_student(sid.upper(), soft=soft):
            success("Done.")
        else:
            error("Operation failed.")
    pause()


def student_menu_loop():
    while True:
        choice = pick_menu(STUDENT_MENU)
        if   choice == "1": add_student_flow()
        elif choice == "2": view_all_students_flow()
        elif choice == "3": search_students_flow()
        elif choice == "4": view_student_profile_flow()
        elif choice == "5": update_student_flow()
        elif choice == "6": delete_student_flow()
        elif choice == "0": break
        else: warn("Invalid option.")


# ════════════════════════════════════════════════════════════════════
#  SUBJECT FLOWS
# ════════════════════════════════════════════════════════════════════

def add_subject_flow():
    section("Add New Subject")

    while True:
        code = ask("Subject Code (e.g. CS101)")
        if validate_subject_code(code):
            break
        error("Code must be 2-5 letters followed by 3-4 digits (e.g. CS101).")

    name = ask("Subject Name")

    console.print("  [cyan]Departments:[/]")
    for i, d in enumerate(list_departments(), 1):
        console.print(f"    {i}. {d}")
    while True:
        try:
            ch = ask_int("Select department number")
            dept = list_departments()[ch - 1]
            break
        except (IndexError, ValueError):
            error("Invalid choice.")

    while True:
        credits = ask_int("Credits (1-6)")
        if 1 <= credits <= 6:
            break
        error("Credits must be 1-6.")

    try:
        db.add_subject({"code": code.upper(), "name": name, "department": dept, "credits": credits})
        success(f"Subject '{name}' ({code.upper()}) added!")
    except ValueError as e:
        error(str(e))
    pause()


def subject_menu_loop():
    while True:
        choice = pick_menu(SUBJECT_MENU)
        if   choice == "1":
            add_subject_flow()
        elif choice == "2":
            section("All Subjects")
            show_subjects_table(db.get_all_subjects())
            pause()
        elif choice == "0": break
        else: warn("Invalid option.")


# ════════════════════════════════════════════════════════════════════
#  GRADE FLOWS
# ════════════════════════════════════════════════════════════════════

def add_grade_flow():
    section("Add / Update Grade")
    sid  = ask("Student ID")
    code = ask("Subject Code")
    while True:
        marks = ask_float("Marks (0-100)")
        if 0 <= marks <= 100:
            break
        error("Marks must be between 0 and 100.")
    while True:
        sem = ask_int("Semester (1-8)")
        if 1 <= sem <= 8:
            break
        error("Invalid semester.")
    try:
        db.add_or_update_grade(sid.upper(), code.upper(), marks, sem)
        success("Grade recorded!")
    except ValueError as e:
        error(str(e))
    pause()


def grade_menu_loop():
    while True:
        choice = pick_menu(GRADE_MENU)
        if   choice == "1":
            add_grade_flow()
        elif choice == "2":
            section("Student Grades")
            sid = ask("Student ID")
            grades = db.get_student_grades(sid.upper())
            gpa    = db.get_student_gpa(sid.upper())
            show_grades_table(grades, gpa)
            pause()
        elif choice == "3":
            section("Student GPA")
            sid = ask("Student ID")
            gpa = db.get_student_gpa(sid.upper())
            console.print(f"\n  GPA for [bold]{sid.upper()}[/]: [green bold]{gpa}[/]\n")
            pause()
        elif choice == "0": break
        else: warn("Invalid option.")


# ════════════════════════════════════════════════════════════════════
#  ATTENDANCE FLOWS
# ════════════════════════════════════════════════════════════════════

def mark_attendance_flow():
    section("Mark Attendance")
    sid    = ask("Student ID")
    code   = ask("Subject Code")
    status = Prompt.ask(
        "  [cyan]Status[/]",
        choices=["Present", "Absent", "Late"],
        default="Present",
    )
    date = ask("Date (YYYY-MM-DD, Enter for today)") or None
    try:
        db.mark_attendance(sid.upper(), code.upper(), status, date)
        success("Attendance marked!")
    except ValueError as e:
        error(str(e))
    pause()


def attendance_menu_loop():
    while True:
        choice = pick_menu(ATTENDANCE_MENU)
        if   choice == "1":
            mark_attendance_flow()
        elif choice == "2":
            section("View Attendance")
            sid  = ask("Student ID")
            code = ask("Subject Code (Enter to view all)")
            records = db.get_student_attendance(sid.upper(), code.upper() or None)
            show_attendance_table(records)
            pause()
        elif choice == "3":
            section("Attendance Percentage")
            sid  = ask("Student ID")
            code = ask("Subject Code")
            pct  = db.get_attendance_percentage(sid.upper(), code.upper())
            color = "green" if pct >= 75 else "red"
            console.print(f"\n  Attendance for [bold]{sid.upper()}[/] in [bold]{code.upper()}[/]: "
                          f"[{color} bold]{pct}%[/]\n")
            if pct < 75:
                warn("Below 75% — student may be barred from exams!")
            pause()
        elif choice == "0": break
        else: warn("Invalid option.")


# ════════════════════════════════════════════════════════════════════
#  REPORT FLOWS
# ════════════════════════════════════════════════════════════════════

def report_menu_loop():
    while True:
        choice = pick_menu(REPORT_MENU)
        if   choice == "1":
            section("Department Statistics")
            show_dept_stats(db.get_department_stats())
            pause()
        elif choice == "2":
            section("Top Students")
            n = ask_int("How many top students to show?", default=10)
            show_top_students(db.get_top_students(n))
            pause()
        elif choice == "3":
            path = rg.export_all_students()
            success(f"Exported → {path}") if path else warn("No data to export.")
            pause()
        elif choice == "4":
            sid = ask("Student ID")
            path = rg.export_student_grades(sid.upper())
            success(f"Exported → {path}") if path else warn("No grades found.")
            pause()
        elif choice == "5":
            path = rg.export_department_report()
            success(f"Exported → {path}") if path else warn("No data.")
            pause()
        elif choice == "6":
            n = ask_int("Number of top students", default=10)
            path = rg.export_top_students(n)
            success(f"Exported → {path}") if path else warn("No grades data.")
            pause()
        elif choice == "0": break
        else: warn("Invalid option.")


# ════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ════════════════════════════════════════════════════════════════════

def main():
    initialize_database()
    print_banner()
    info("Database initialized. Type 6 to load demo data if this is your first run.\n")

    while True:
        choice = pick_menu(MAIN_MENU)
        if   choice == "1": student_menu_loop()
        elif choice == "2": subject_menu_loop()
        elif choice == "3": grade_menu_loop()
        elif choice == "4": attendance_menu_loop()
        elif choice == "5": report_menu_loop()
        elif choice == "6":
            if ask_confirm("Load demo students, subjects, grades and attendance?"):
                seed_demo_data()
                success("Demo data loaded! Try viewing students or reports.")
            pause()
        elif choice == "0":
            console.print("\n  [bold cyan]Goodbye! 👋[/]\n")
            sys.exit(0)
        else:
            warn("Invalid option. Please choose from the menu.")


if __name__ == "__main__":
    main()
