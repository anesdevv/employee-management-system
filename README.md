<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme-hero-dark.svg">
  <img src="assets/readme-hero-light.svg" width="100%" alt="Employee Management System desktop architecture">
</picture>

# Employee Management System

Desktop employee and department management console built with **Python**, **CustomTkinter**, **SQLite**, and **ReportLab** (`Gestion des Employés`).

## Quick start

> Commands below are verified from [`employee_manager/main.py`](employee_manager/main.py) (not executed during this README update). Note that `main.py` imports local modules (`i18n`, `database`, `views`) relative to `employee_manager/`, so run it from inside that folder.

```bash
git clone https://github.com/anesdevv/employee-management-system.git
cd employee-management-system
pip install customtkinter Pillow reportlab
cd employee_manager
python main.py
```

## What it does

- **Authentication & Dashboard (`views/login_view.py`, `views/dashboard_view.py`):** Admin sign-in with overview metrics (staff count, average salary in DZD, department count, 5 most recent hires).
- **Employee & Department CRUD (`views/employees_view.py`, `views/departments_view.py`):** Add, edit, search, and filter records by department or salary range; prevents deleting departments that still have assigned employees.
- **PDF Roster Export & Bilingual UI (`pdf_export.py`, `lang/`):** Exports formatted staff tables via ReportLab and switches between English and French (`en.json` / `fr.json`).

## Current scope & limits

- Academic desktop project using local SQLite (`employees.db`).
- No `requirements.txt` or `LICENSE` file is currently committed in this repository.

Built by [Sebai Anes](https://github.com/anesdevv).
