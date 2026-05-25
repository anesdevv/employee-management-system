# Employee Management System — PRD

## Summary

Desktop app built with Python + CustomTkinter + SQLite for a school project. Target: look and feel like real company software. Win criteria is a polished, bug-free demo — not complexity. Single "wow feature": PDF export of employee list. Bilingual UI: French and English, switchable at runtime. Windows only.

---

## Problem

Teachers grade school projects on first impressions and demo reliability. Most student apps look like terminal scripts or broken GUIs. This app wins by looking expensive and working perfectly on demo day. Bilingual support adds a professional touch that separates it further from other projects.

---

## Users

| User | Description |
|------|-------------|
| Admin | Single user. Logs in, manages all data. No multi-user, no roles. |

---

## Tech Stack

| Layer | Choice | Reason |
|-------|--------|--------|
| Language | Python 3.11+ | School requirement |
| UI | CustomTkinter | Modern dark UI, no extra install friction |
| Database | SQLite | Zero config, single file, portable |
| PDF Export | ReportLab | Pure Python, no external dependencies |
| i18n | Custom JSON-based translation loader | No external lib needed, full control |

---

## Internationalization (i18n)

### Approach
- All UI strings stored in two JSON files: `lang/fr.json` and `lang/en.json`
- Active language stored in a global `AppState.lang` variable
- Language toggle button visible in the sidebar at all times (shows current language flag label: `FR` / `EN`)
- Switching language re-renders the active view immediately — no restart required
- PDF export uses the active language at time of export

### Translation Files

`lang/en.json` and `lang/fr.json` must cover every string in the UI. Structure:

```json
{
  "app_name": "Employee Manager",
  "nav_dashboard": "Dashboard",
  "nav_employees": "Employees",
  "nav_departments": "Departments",
  "nav_logout": "Logout",
  "login_title": "Sign In",
  "login_username": "Username",
  "login_password": "Password",
  "login_button": "Login",
  "login_error": "Invalid credentials",
  "dashboard_total_employees": "Total Employees",
  "dashboard_avg_salary": "Average Salary",
  "dashboard_total_departments": "Departments",
  "dashboard_newest": "Newest Employee",
  "dashboard_recent_title": "Recently Hired",
  "emp_add": "Add Employee",
  "emp_export_pdf": "Export to PDF",
  "emp_search_placeholder": "Search...",
  "emp_filter_department": "Department",
  "emp_filter_salary_min": "Min Salary",
  "emp_filter_salary_max": "Max Salary",
  "emp_clear_filters": "Clear Filters",
  "emp_col_id": "ID",
  "emp_col_name": "Full Name",
  "emp_col_department": "Department",
  "emp_col_position": "Position",
  "emp_col_salary": "Salary",
  "emp_col_hire_date": "Hire Date",
  "emp_col_actions": "Actions",
  "emp_edit": "Edit",
  "emp_delete": "Delete",
  "emp_no_results": "No employees found",
  "modal_add_title": "Add Employee",
  "modal_edit_title": "Edit Employee",
  "modal_first_name": "First Name",
  "modal_last_name": "Last Name",
  "modal_email": "Email",
  "modal_phone": "Phone",
  "modal_department": "Department",
  "modal_position": "Position",
  "modal_salary": "Salary",
  "modal_hire_date": "Hire Date (YYYY-MM-DD)",
  "modal_save": "Save",
  "modal_cancel": "Cancel",
  "modal_required_error": "Please fill all required fields",
  "dept_add": "Add Department",
  "dept_col_id": "ID",
  "dept_col_name": "Department Name",
  "dept_col_count": "Employees",
  "dept_col_actions": "Actions",
  "dept_delete_error": "Cannot delete a department with assigned employees",
  "dept_no_results": "No departments found",
  "confirm_delete_title": "Confirm Delete",
  "confirm_delete_message": "Are you sure you want to delete this employee?",
  "confirm_yes": "Yes, Delete",
  "confirm_no": "Cancel",
  "pdf_header_title": "Employee Report",
  "pdf_generated_on": "Generated on",
  "pdf_total": "Total employees",
  "pdf_page": "Page",
  "error_db": "Database error. Please restart the app.",
  "error_pdf": "Failed to export PDF."
}
```

French equivalent keys in `lang/fr.json`:

```json
{
  "app_name": "Gestion des Employés",
  "nav_dashboard": "Tableau de bord",
  "nav_employees": "Employés",
  "nav_departments": "Départements",
  "nav_logout": "Déconnexion",
  "login_title": "Connexion",
  "login_username": "Nom d'utilisateur",
  "login_password": "Mot de passe",
  "login_button": "Se connecter",
  "login_error": "Identifiants invalides",
  "dashboard_total_employees": "Total Employés",
  "dashboard_avg_salary": "Salaire Moyen",
  "dashboard_total_departments": "Départements",
  "dashboard_newest": "Dernier Employé",
  "dashboard_recent_title": "Récemment Embauchés",
  "emp_add": "Ajouter un Employé",
  "emp_export_pdf": "Exporter en PDF",
  "emp_search_placeholder": "Rechercher...",
  "emp_filter_department": "Département",
  "emp_filter_salary_min": "Salaire Min",
  "emp_filter_salary_max": "Salaire Max",
  "emp_clear_filters": "Effacer les filtres",
  "emp_col_id": "ID",
  "emp_col_name": "Nom Complet",
  "emp_col_department": "Département",
  "emp_col_position": "Poste",
  "emp_col_salary": "Salaire",
  "emp_col_hire_date": "Date d'embauche",
  "emp_col_actions": "Actions",
  "emp_edit": "Modifier",
  "emp_delete": "Supprimer",
  "emp_no_results": "Aucun employé trouvé",
  "modal_add_title": "Ajouter un Employé",
  "modal_edit_title": "Modifier l'Employé",
  "modal_first_name": "Prénom",
  "modal_last_name": "Nom",
  "modal_email": "Email",
  "modal_phone": "Téléphone",
  "modal_department": "Département",
  "modal_position": "Poste",
  "modal_salary": "Salaire",
  "modal_hire_date": "Date d'embauche (AAAA-MM-JJ)",
  "modal_save": "Enregistrer",
  "modal_cancel": "Annuler",
  "modal_required_error": "Veuillez remplir tous les champs obligatoires",
  "dept_add": "Ajouter un Département",
  "dept_col_id": "ID",
  "dept_col_name": "Nom du Département",
  "dept_col_count": "Employés",
  "dept_col_actions": "Actions",
  "dept_delete_error": "Impossible de supprimer un département avec des employés assignés",
  "dept_no_results": "Aucun département trouvé",
  "confirm_delete_title": "Confirmer la suppression",
  "confirm_delete_message": "Voulez-vous vraiment supprimer cet employé ?",
  "confirm_yes": "Oui, Supprimer",
  "confirm_no": "Annuler",
  "pdf_header_title": "Rapport des Employés",
  "pdf_generated_on": "Généré le",
  "pdf_total": "Total employés",
  "pdf_page": "Page",
  "error_db": "Erreur base de données. Veuillez redémarrer.",
  "error_pdf": "Échec de l'export PDF."
}
```

### Translation Helper

```python
# i18n.py
import json

class I18n:
    def __init__(self):
        self.lang = "fr"  # default language
        self.strings = {}
        self.load(self.lang)

    def load(self, lang: str):
        self.lang = lang
        with open(f"lang/{lang}.json", encoding="utf-8") as f:
            self.strings = json.load(f)

    def t(self, key: str) -> str:
        return self.strings.get(key, key)  # fallback: return the key itself

i18n = I18n()  # singleton, imported everywhere
```

All views call `i18n.t("key")` for every label, button, placeholder, and column header. On language switch: call `i18n.load(new_lang)` then re-render the active view.

---

## Data Models

### Employee
| Field | Type | Notes |
|-------|------|-------|
| id | INTEGER PK | Auto-increment |
| first_name | TEXT | Required |
| last_name | TEXT | Required |
| email | TEXT | Unique |
| phone | TEXT | |
| department_id | INTEGER FK | Required |
| position | TEXT | Job title |
| salary | REAL | Required |
| hire_date | TEXT | ISO format YYYY-MM-DD |
| avatar | TEXT | NULL → show default avatar |

### Department
| Field | Type | Notes |
|-------|------|-------|
| id | INTEGER PK | Auto-increment |
| name | TEXT | Unique, required |

### User (Auth)
| Field | Type | Notes |
|-------|------|-------|
| id | INTEGER PK | |
| username | TEXT | |
| password_hash | TEXT | SHA-256 |

Seed one admin account on first run: `admin / admin123`.

---

## Screens & Features

### 1. Loading Screen
- App logo + school logo
- Progress bar animation (fake, 2–3 seconds)
- App name rendered in active language
- Fade transition into login

### 2. Login
- Labels and placeholders from `i18n`
- Username + password fields
- Login button
- Error label on wrong credentials
- Language toggle button (top-right corner): switches between `FR` and `EN` before login too

### 3. Main Shell (Sidebar Layout)
- Left sidebar: app logo, nav links, logged-in user label, logout button, language toggle at bottom
- Right content area: swaps between views without reopening windows
- Sidebar nav items use `i18n` keys: Dashboard, Employees, Departments

### 4. Dashboard
Four stat cards at top — all labels from `i18n`:
| i18n Key | Value |
|----------|-------|
| `dashboard_total_employees` | COUNT(*) |
| `dashboard_avg_salary` | AVG(salary) formatted as currency |
| `dashboard_total_departments` | COUNT(*) |
| `dashboard_newest` | Full name + hire date |

Below cards: table of 5 most recently hired employees. Column headers from `i18n`.

### 5. Employees View

**Table columns:** ID, Avatar, Full Name, Department, Position, Salary, Hire Date, Actions — all headers from `i18n`

**Search & Filter bar:**
- Text input placeholder: `i18n.t("emp_search_placeholder")`
- Department dropdown: `i18n.t("emp_filter_department")`
- Salary min/max inputs
- Clear Filters button

**Toolbar:** Add Employee, Export to PDF — labels from `i18n`

**Add / Edit Modal:** All field labels, placeholders, save/cancel from `i18n`

**Delete:** Confirmation dialog text from `i18n`

### 6. Departments View
- All labels, column headers, error messages from `i18n`
- Table: ID, Department Name, Employee Count, Actions
- Add Department modal: single name field
- Cannot delete department with employees assigned

---

## PDF Export

Triggered from Employees toolbar. Exports currently filtered list (or all if no filter).

**Report contents:**
- Header: `i18n.t("pdf_header_title")` + school logo + `i18n.t("pdf_generated_on")` + date
- Summary: `i18n.t("pdf_total")` + count
- Table: ID, Full Name, Department, Position, Salary, Hire Date — all column headers translated
- Footer: `i18n.t("pdf_page")` + page number

PDF language matches the active UI language at time of export.  
Library: `ReportLab`. Output: save-file dialog.

---

## UI Spec

| Property | Value |
|----------|-------|
| Theme | Dark |
| Accent color | `#1E90FF` (Dodger Blue) |
| Background | `#1C1C2E` |
| Surface (cards, sidebar) | `#2A2A3E` |
| Text primary | `#FFFFFF` |
| Text secondary | `#A0A0B0` |
| Border radius | 10px on all cards and buttons |
| Font | Segoe UI, 13px base |

**Language toggle button:** pill-shaped, shown in sidebar bottom and login top-right. Displays `🇫🇷 FR` or `🇬🇧 EN`. Switches instantly.  
**Sidebar width:** 220px fixed  
**Buttons:** rounded corners, hover color shift to lighter blue  
**Stat cards:** icon top-left, large number, label below, subtle border  

---

## Animations & Polish

| Moment | Effect |
|--------|--------|
| App start | Loading screen with progress bar |
| View switch | Frame swap (instant or 100ms fade — avoid jank) |
| Language switch | Re-render active view, no flash |
| Modal open | Center pop |
| Delete confirmation | Dialog with red confirm button |
| Login error | Shake animation on input fields |

---

## File Structure

```
employee_manager/
├── main.py
├── auth.py
├── database.py
├── models.py
├── i18n.py                  # Translation singleton
├── pdf_export.py
├── lang/
│   ├── fr.json              # French strings
│   └── en.json              # English strings
├── views/
│   ├── login_view.py
│   ├── dashboard_view.py
│   ├── employees_view.py
│   └── departments_view.py
├── components/
│   ├── sidebar.py
│   ├── stat_card.py
│   ├── employee_modal.py
│   └── confirm_dialog.py
├── assets/
│   ├── logo.png
│   └── default_avatar.png
└── employees.db
```

---

## Error Handling Rules

- DB errors: catch all SQLite exceptions, show translated dialog using `i18n.t("error_db")`
- Empty table: show translated placeholder (`emp_no_results`, `dept_no_results`)
- PDF failure: show `i18n.t("error_pdf")` dialog
- Login: always show `i18n.t("login_error")` — never distinguish "user not found" vs "wrong password"
- Missing translation key: `i18n.t()` returns the key string as fallback — no crash

---

## Out of Scope

- More than 2 languages
- Language preference persistence across sessions (always starts in French)
- Multi-user / roles
- Cloud sync or online DB
- Employee photo upload
- Attendance or payroll modules
- Mobile or web version
- AI, face recognition, fingerprint

---

## Demo Day Checklist

- [ ] Loading screen shows school logo and app name in French
- [ ] Language toggle switches all UI text instantly between FR and EN
- [ ] PDF export uses the active language at time of export
- [ ] Login works with `admin / admin123`
- [ ] Add, edit, delete employee all work without crash
- [ ] Search and filters return correct results
- [ ] Department management works with delete guard
- [ ] Dashboard stats are accurate
- [ ] App runs on a fresh Windows machine with `python main.py`
- [ ] No console errors visible during demo
- [ ] DB file persists between app restarts
