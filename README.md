# 🎓 Student Management System

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-Pytest-orange?logo=pytest)](https://pytest.org)

A full-featured, command-line **Student Management System** built with Python and SQLite. Manage students, subjects, grades, and attendance from a beautiful terminal interface powered by the **Rich** library.

---

## ✨ Features

| Module | Capabilities |
|---|---|
| 👤 **Students** | Add, view, search, update, soft-delete student records |
| 📚 **Subjects** | Add and browse subjects with credit hours |
| 📊 **Grades** | Record marks, auto-calculate letter grades & GPA |
| 📅 **Attendance** | Mark Present / Absent / Late, compute attendance % |
| 📈 **Reports** | Department stats, top students, export to CSV |

**Additional highlights:**
- 🔐 **SQLite** with foreign key enforcement & cascade deletes
- 🎨 **Rich** library for coloured tables, panels, and prompts
- ✅ **Input validation** — emails, phone numbers, student IDs
- 🌱 **Seed demo data** with one keystroke
- 🧪 **25+ Unit tests** with Pytest
- 📁 **Clean project structure** — modular, easy to extend

---

## 📁 Project Structure

```
student_management_system/
│
├── main.py                   # Entry point — CLI menu system
├── requirements.txt
├── students.db               # SQLite database (auto-created)
│
├── database/
│   ├── __init__.py
│   └── db_manager.py         # All CRUD & query functions
│
├── reports/
│   ├── __init__.py
│   └── report_generator.py   # CSV export functions
│
├── utils/
│   ├── __init__.py
│   ├── ui.py                 # Rich-powered tables & prompts
│   └── validators.py         # Input validators & seed data
│
├── tests/
│   └── test_sms.py           # Pytest unit tests
│
└── reports_output/           # Exported CSV files go here
```

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/student-management-system.git
cd student-management-system
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python main.py
```

> First time? Choose **option 6 → Load Demo Data** to populate the database with sample students, subjects, grades, and attendance records.

---

## 🖥️ Screenshots

```
╭──────────────────────────────────────╮
│  🎓  Student Management System       │
│      Built with Python & SQLite      │
╰──────────────────────────────────────╯

  MAIN MENU
  ─────────────────────────────
  [1] Student Management
  [2] Subject Management
  [3] Grades
  [4] Attendance
  [5] Reports & Analytics
  [6] Load Demo Data
  [0] Exit
```

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

Sample output:
```
tests/test_sms.py::TestStudents::test_add_student          PASSED
tests/test_sms.py::TestStudents::test_get_student_by_id    PASSED
tests/test_sms.py::TestGrades::test_gpa_calculation        PASSED
tests/test_sms.py::TestAttendance::test_attendance_percentage PASSED
...
25 passed in 0.42s
```

---

## 📊 Grade Scale

| Marks | Grade | GPA Points |
|-------|-------|-----------|
| 90–100 | A+ | 4.0 |
| 80–89 | A | 3.7 |
| 70–79 | B+ | 3.3 |
| 60–69 | B | 3.0 |
| 50–59 | C | 2.0 |
| 40–49 | D | 1.0 |
| Below 40 | F | 0.0 |

---

## 🛠️ Tech Stack

- **Python 3.10+** — core language
- **SQLite 3** — embedded relational database (via `sqlite3` stdlib)
- **Rich** — terminal formatting, tables, panels, prompts
- **Pytest** — unit testing

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Your Name**  
📧 your.email@example.com  
🔗 [LinkedIn](https://linkedin.com/in/yourprofile) | [GitHub](https://github.com/yourusername)
