# Employee Management System (Gestion des Employés)

A desktop employee management application built with Python, CustomTkinter, and SQLite. Developed as an academic project, it includes employee and department directory management, salary metrics, PDF export, and a bilingual English/French interface.

---

## Interface

The desktop UI uses a dark theme (`#1C1C2E` and `#2A2A3E`) with custom icons and summary cards.

- High-contrast icon set sized up to 40x40px in navigation menus and 80x80px on metric cards
- Rounded containers, interactive hover states, and dynamic progress bars

---

## Features

- Authentication: administrator login with session management
- Overview dashboard:
  - Metric cards for total employee count, average salary in DZD, total departments, and newest hire
  - Live localized date and time indicator
  - Table displaying the five most recently hired staff members
- Employee directory and CRUD actions:
  - Add, update, view, and delete employee records
  - Fields: first name, last name, email, phone, department, position, salary, and hire date
  - Filtering by search terms, department dropdowns, and salary range sliders
- Department management: department records with active staff tallies and restrictions preventing the deletion of departments that still contain assigned employees
- PDF export: directory rosters generated via ReportLab with headers, page numbering, and salary totals
- Bilingual interface: one-click language toggle between English and French across all screens
- About screen: application version, creator credentials, and external links

---

## Tech stack and architecture

- Frontend: [CustomTkinter](https://github.com/tomschrogel/customtkinter) for modern dark-themed widgets
- Application logic: Python 3.8+
- Storage: SQLite3 with foreign key constraints
- Imaging: Pillow (PIL)
- PDF generation: ReportLab
- Localization: JSON-based translation dictionaries

### Project structure

```text
├── employee_manager/
│   ├── assets/              # Icons and application logo
│   ├── components/          # Reusable UI widgets (sidebar, stat card, etc.)
│   ├── lang/                # Bilingual localizations (en.json, fr.json)
│   ├── views/               # Screen modules (dashboard, employees, about, login)
│   ├── auth.py              # User session controls
│   ├── database.py          # SQLite database connection & structures
│   ├── i18n.py              # Language translation manager
│   ├── pdf_export.py        # PDF reporter library
│   └── main.py              # Application main entry point
├── PRD_Employee_Management_System.md
└── README.md                # Project documentation
```

---

## Installation and setup

### Prerequisites

- Python 3.8 or higher installed on your system

### 1. Clone the repository

```bash
git clone https://github.com/anesdevv/employee-management-system.git
cd employee-management-system
```

### 2. Install dependencies

```bash
pip install customtkinter Pillow reportlab
```

### 3. Run the application

```bash
python employee_manager/main.py
```

---

## Author

Developed by Sebai Anes as an academic project.

- GitHub: [https://github.com/anesdevv](https://github.com/anesdevv)
- Instagram: [https://www.instagram.com/sebaianes/](https://www.instagram.com/sebaianes/)
