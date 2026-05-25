# 📊 Employee Management System — Gestion des Employés

> **Projet Académique Premium** — A state-of-the-art, high-fidelity Employee Management application built with Python, CustomTkinter, and SQLite. Elevated with a fully custom glassmorphic visual theme, ultra-large high-fidelity vector icons, dynamic analytics dashboard, and native bilingual (English & French) support.

---

## 🌟 Visual Preview & Theme Design
This application utilizes a custom-curated dark enterprise theme (`#1C1C2E` and `#2A2A3E`) inspired by modern visual trends.
* **Cohesive Premium Icon Set**: Custom-designed PNG icons (ranging up to **40x40px** in the menus and **80x80px** on stat cards) replace old standard emojis, creating a unified, high-contrast, glowing neon-blue and indigo accent scheme.
* **Glassmorphism Design**: Sleek rounded frames, interactive hover states, dynamic progress bars, and subtle modern separators.

---

## ✨ Key Features
* **🔐 Secure Authentication**: Administrator login screen with encrypted session state handlers.
* **📊 Analytics Dashboard**:
  * Giant glowing stat cards tracking **Total Employees**, **Average Salary (DZD)**, **Total Departments**, and the **Newest Hire**.
  * Dynamic, live localized date & time tracker.
  * Real-time table showcasing the 5 most recently hired employees.
* **👥 Employee Directory & CRUD**:
  * Robust database interface to add, view, edit, and delete employee records.
  * Detailed fields: First Name, Last Name, Email, Phone, Department, Position, Salary, and Hire Date.
  * Advanced real-time filtering: search query bar, department filters, and minimum/maximum salary sliders.
* **🏢 Department Manager**: Full organization structure management, displaying active departments and employee tallies, with safety restrictions preventing deletion of active departments.
* **📄 PDF Export Utility**: Exports beautiful, formatted professional reports of the employee directory, complete with auto-generated headers, page counters, and summaries.
* **🌐 Bilingual translation (i18n)**: One-click toggle between **English (🇬🇧 EN)** and **French (🇫🇷 FR)** across all views.
* **ℹ️ Premium About Screen**: Showcases system credentials, application logo (size **180x180px**), version tracking, and direct interactive browser links to the creator's social profiles.

---

## 🛠️ Tech Stack & Architecture
* **Frontend**: [CustomTkinter](https://github.com/tomschrogel/customtkinter) (Modern dark mode widgets)
* **Backend Logic**: Python 3.x
* **Database**: SQLite3 (Local storage, relational constraints)
* **Image Processing**: Pillow (PIL)
* **Reporting Engine**: ReportLab (Native PDF generation)
* **Translation**: Custom JSON-based dynamic translation dictionary

### Project Structure
```text
├── employee_manager/
│   ├── assets/              # Premium custom PNG icons & logos
│   ├── components/          # Reusable UI widgets (sidebar, stat card, etc.)
│   ├── lang/                # Bilingual localizations (en.json, fr.json)
│   ├── views/               # Screen modules (dashboard, employees, about, login)
│   ├── auth.py              # User session controls
│   ├── database.py          # SQLite database connection & structures
│   ├── i18n.py              # Language translation manager
│   ├── pdf_export.py        # PDF reporter library
│   └── main.py              # Application main entry point
├── PRD_Employee_Management_System.md
└── README.md                # Comprehensive project documentation
```

---

## 🚀 Installation & Launch

### Prerequisites
* Python 3.8 or higher installed on your computer.

### Step 1: Clone the Repository
```bash
git clone https://github.com/anesdevv/employee-management-system.git
cd "employee-management-system"
```

### Step 2: Install Dependencies
Install all required UI and reporting libraries:
```bash
pip install customtkinter Pillow reportlab
```

### Step 3: Run the Application
Start the program directly:
```bash
python employee_manager/main.py
```

---

## 👥 Creator Credit & Developer Socials
This project was conceptualized and developed as an academic memoir by **SEBAI ANES**.

* **GitHub Repository**: [https://github.com/anesdevv](https://github.com/anesdevv)
* **Instagram Profile**: [https://www.instagram.com/sebaianes/](https://www.instagram.com/sebaianes/)

---
*Created with 💙 by SEBAI ANES — 2026.*
