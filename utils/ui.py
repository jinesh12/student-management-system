"""
UI Helpers — pretty tables, prompts, and banners using the Rich library
"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, FloatPrompt, Confirm
from rich import box
from rich.text import Text

console = Console()


# ──────────────────────────── Printing helpers ────────────────────────────────

def print_banner():
    text = Text()
    text.append("🎓  Student Management System\n", style="bold cyan")
    text.append("    Built with Python & SQLite", style="dim")
    console.print(Panel(text, border_style="cyan", padding=(1, 4)))


def success(msg: str):
    console.print(f"  [bold green]✔[/] {msg}")


def error(msg: str):
    console.print(f"  [bold red]✘[/] {msg}")


def info(msg: str):
    console.print(f"  [bold blue]ℹ[/] {msg}")


def warn(msg: str):
    console.print(f"  [bold yellow]⚠[/] {msg}")


def section(title: str):
    console.print(f"\n[bold magenta]── {title} ──[/]")


# ──────────────────────────── Table renderers ─────────────────────────────────

def show_students_table(students: list):
    if not students:
        warn("No students found.")
        return
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan",
                  title=f"[bold]Students ({len(students)})[/]")
    for col in ("ID", "Student ID", "Name", "Email", "Department", "Semester", "Enrolled"):
        table.add_column(col)
    for s in students:
        table.add_row(
            str(s["id"]),
            s["student_id"],
            f"{s['first_name']} {s['last_name']}",
            s["email"],
            s["department"],
            str(s["semester"]),
            s.get("enrolled_on", "—"),
        )
    console.print(table)


def show_student_detail(s: dict, gpa: float = None):
    lines = [
        f"[bold]Name:[/]        {s['first_name']} {s['last_name']}",
        f"[bold]Student ID:[/] {s['student_id']}",
        f"[bold]Email:[/]      {s['email']}",
        f"[bold]Phone:[/]      {s.get('phone') or '—'}",
        f"[bold]Department:[/] {s['department']}",
        f"[bold]Semester:[/]   {s['semester']}",
        f"[bold]DOB:[/]        {s.get('date_of_birth') or '—'}",
        f"[bold]Address:[/]    {s.get('address') or '—'}",
        f"[bold]Enrolled:[/]   {s.get('enrolled_on', '—')}",
    ]
    if gpa is not None:
        lines.append(f"[bold]GPA:[/]        [green]{gpa}[/]")
    console.print(Panel("\n".join(lines),
                        title="[bold cyan]Student Profile[/]",
                        border_style="cyan"))


def show_grades_table(grades: list, gpa: float):
    if not grades:
        warn("No grades recorded.")
        return
    table = Table(box=box.ROUNDED, header_style="bold cyan",
                  title="[bold]Academic Record[/]")
    for col in ("Semester", "Code", "Subject", "Credits", "Marks", "Grade"):
        table.add_column(col, justify="center")
    for g in grades:
        color = _grade_color(g["grade"])
        table.add_row(
            str(g["semester"]),
            g["code"],
            g["subject"],
            str(g["credits"]),
            f"{g['marks']:.1f}",
            f"[{color}]{g['grade']}[/]",
        )
    console.print(table)
    console.print(f"\n  [bold]Cumulative GPA:[/] [green]{gpa}[/]\n")


def show_attendance_table(records: list):
    if not records:
        warn("No attendance records found.")
        return
    table = Table(box=box.ROUNDED, header_style="bold cyan",
                  title="[bold]Attendance Record[/]")
    for col in ("Date", "Subject", "Code", "Status"):
        table.add_column(col, justify="center")
    for r in records:
        color = {"Present": "green", "Absent": "red", "Late": "yellow"}.get(r["status"], "white")
        table.add_row(r["date"], r["subject"], r["code"],
                      f"[{color}]{r['status']}[/]")
    console.print(table)


def show_subjects_table(subjects: list):
    if not subjects:
        warn("No subjects found.")
        return
    table = Table(box=box.ROUNDED, header_style="bold cyan",
                  title=f"[bold]Subjects ({len(subjects)})[/]")
    for col in ("ID", "Code", "Name", "Department", "Credits"):
        table.add_column(col)
    for s in subjects:
        table.add_row(str(s["id"]), s["code"], s["name"], s["department"], str(s["credits"]))
    console.print(table)


def show_dept_stats(stats: list):
    table = Table(box=box.ROUNDED, header_style="bold cyan",
                  title="[bold]Department Statistics[/]")
    table.add_column("Department")
    table.add_column("Total Students", justify="center")
    table.add_column("Avg Semester", justify="center")
    for s in stats:
        table.add_row(s["department"], str(s["total_students"]),
                      f"{s['avg_semester']:.1f}")
    console.print(table)


def show_top_students(students: list):
    table = Table(box=box.ROUNDED, header_style="bold cyan",
                  title="[bold]🏆 Top Students by GPA[/]")
    table.add_column("Rank", justify="center")
    table.add_column("Student ID")
    table.add_column("Name")
    table.add_column("Department")
    table.add_column("GPA", justify="center")
    for i, s in enumerate(students, 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"#{i}")
        table.add_row(
            str(medal),
            s["student_id"],
            f"{s['first_name']} {s['last_name']}",
            s["department"],
            f"[green]{s['gpa']}[/]",
        )
    console.print(table)


# ──────────────────────────── Input helpers ───────────────────────────────────

def ask(prompt: str, default: str = "") -> str:
    return Prompt.ask(f"  [cyan]{prompt}[/]", default=default).strip()


def ask_int(prompt: str, default: int = None) -> int:
    return IntPrompt.ask(f"  [cyan]{prompt}[/]", default=default)


def ask_float(prompt: str) -> float:
    return FloatPrompt.ask(f"  [cyan]{prompt}[/]")


def ask_confirm(prompt: str) -> bool:
    return Confirm.ask(f"  [yellow]{prompt}[/]")


def _grade_color(grade: str) -> str:
    return {"A+": "bold green", "A": "green", "B+": "cyan",
            "B": "blue", "C": "yellow", "D": "orange3", "F": "red"}.get(grade, "white")
