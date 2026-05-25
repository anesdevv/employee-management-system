import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "employees.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    """)

    # Create departments table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );
    """)

    # Create employees table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        department_id INTEGER NOT NULL,
        position TEXT,
        salary REAL NOT NULL,
        hire_date TEXT NOT NULL,
        avatar TEXT,
        FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
    );
    """)

    conn.commit()

    # Seed Admin Account
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("admin", hash_password("admin123"))
        )
        conn.commit()

    # Seed Departments (for demo purposes)
    cursor.execute("SELECT COUNT(*) FROM departments")
    if cursor.fetchone()[0] == 0:
        depts = [
            "Ressources Humaines",
            "Informatique",
            "Finance",
            "Marketing",
            "Recherche & Développement"
        ]
        for dept in depts:
            cursor.execute("INSERT INTO departments (name) VALUES (?)", (dept,))
        conn.commit()

    # Seed Employees (for polished demo)
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        # Get department IDs
        cursor.execute("SELECT id, name FROM departments")
        dept_map = {row["name"]: row["id"] for row in cursor.fetchall()}

        employees_data = [
            ("Jean", "Dupont", "jean.dupont@company.com", "+33 6 1234 5678", dept_map["Informatique"], "Développeur Senior", 55000.0, "2024-01-15", None),
            ("Marie", "Laurent", "marie.laurent@company.com", "+33 6 8765 4321", dept_map["Ressources Humaines"], "Directrice RH", 62000.0, "2023-05-10", None),
            ("Pierre", "Martin", "pierre.martin@company.com", "+33 6 1122 3344", dept_map["Finance"], "Contrôleur Financier", 48000.0, "2025-02-01", None),
            ("Sophie", "Dubois", "sophie.dubois@company.com", "+33 6 5566 7788", dept_map["Marketing"], "Chef de Produit", 45000.0, "2025-11-20", None),
            ("Thomas", "Bernard", "thomas.bernard@company.com", "+33 6 9900 1122", dept_map["Informatique"], "Ingénieur DevOps", 52000.0, "2026-03-12", None),
        ]

        for emp in employees_data:
            cursor.execute("""
            INSERT INTO employees (first_name, last_name, email, phone, department_id, position, salary, hire_date, avatar)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, emp)
        conn.commit()

    conn.close()

# Database Query & Mutation Helper Functions

def get_departments():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Query departments with active employee count
    cursor.execute("""
    SELECT d.id, d.name, COUNT(e.id) as employee_count
    FROM departments d
    LEFT JOIN employees e ON d.id = e.department_id
    GROUP BY d.id
    ORDER BY d.name ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_department(name: str) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO departments (name) VALUES (?)", (name.strip(),))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()
    return success

def delete_department(dept_id: int) -> tuple[bool, str]:
    """
    Tries to delete a department. Returns (success, error_key).
    Will fail if employees are still assigned (ON DELETE RESTRICT and check count).
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Check if there are active employees manually to be safe
        cursor.execute("SELECT COUNT(*) FROM employees WHERE department_id = ?", (dept_id,))
        if cursor.fetchone()[0] > 0:
            return False, "dept_delete_error"

        cursor.execute("DELETE FROM departments WHERE id = ?", (dept_id,))
        conn.commit()
        return True, ""
    except sqlite3.Error as e:
        print(f"DB Error: {e}")
        return False, "error_db"
    finally:
        conn.close()

def get_employees(filters=None) -> list[dict]:
    """
    Fetches employees applying optional filters.
    filters can include:
      - search: string (match against name or position)
      - department_id: int or 'All'
      - salary_min: float or None
      - salary_max: float or None
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
    SELECT e.id, e.first_name, e.last_name, e.email, e.phone, e.department_id,
           d.name as department_name, e.position, e.salary, e.hire_date, e.avatar
    FROM employees e
    JOIN departments d ON e.department_id = d.id
    WHERE 1=1
    """
    params = []

    if filters:
        search = filters.get("search", "")
        if search:
            query += " AND (e.first_name LIKE ? OR e.last_name LIKE ? OR e.position LIKE ?)"
            term = f"%{search}%"
            params.extend([term, term, term])

        dept_id = filters.get("department_id")
        if dept_id and dept_id != "All" and dept_id != "":
            query += " AND e.department_id = ?"
            params.append(int(dept_id))

        salary_min = filters.get("salary_min")
        if salary_min is not None and salary_min != "":
            try:
                query += " AND e.salary >= ?"
                params.append(float(salary_min))
            except ValueError:
                pass

        salary_max = filters.get("salary_max")
        if salary_max is not None and salary_max != "":
            try:
                query += " AND e.salary <= ?"
                params.append(float(salary_max))
            except ValueError:
                pass

    query += " ORDER BY e.id DESC"
    
    try:
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print(f"Database query error: {e}")
        return []
    finally:
        conn.close()

def add_employee(first_name, last_name, email, phone, department_id, position, salary, hire_date, avatar=None) -> tuple[bool, str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO employees (first_name, last_name, email, phone, department_id, position, salary, hire_date, avatar)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (first_name.strip(), last_name.strip(), email.strip(), phone.strip() if phone else None,
              int(department_id), position.strip(), float(salary), hire_date.strip(), avatar))
        conn.commit()
        return True, ""
    except sqlite3.IntegrityError as e:
        print(f"DB Integrity Error: {e}")
        return False, "email_unique_error"  # custom or general
    except sqlite3.Error as e:
        print(f"DB Error: {e}")
        return False, "error_db"
    finally:
        conn.close()

def update_employee(emp_id, first_name, last_name, email, phone, department_id, position, salary, hire_date, avatar=None) -> tuple[bool, str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        UPDATE employees
        SET first_name = ?, last_name = ?, email = ?, phone = ?, department_id = ?, position = ?, salary = ?, hire_date = ?, avatar = ?
        WHERE id = ?
        """, (first_name.strip(), last_name.strip(), email.strip(), phone.strip() if phone else None,
              int(department_id), position.strip(), float(salary), hire_date.strip(), avatar, int(emp_id)))
        conn.commit()
        return True, ""
    except sqlite3.IntegrityError as e:
        print(f"DB Integrity Error: {e}")
        return False, "email_unique_error"
    except sqlite3.Error as e:
        print(f"DB Error: {e}")
        return False, "error_db"
    finally:
        conn.close()

def delete_employee(emp_id: int) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        conn.commit()
        success = True
    except sqlite3.Error:
        success = False
    finally:
        conn.close()
    return success

def get_dashboard_stats() -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    stats = {
        "total_employees": 0,
        "avg_salary": 0.0,
        "total_departments": 0,
        "newest_employee": ""
    }
    
    try:
        # Total employees
        cursor.execute("SELECT COUNT(*) FROM employees")
        stats["total_employees"] = cursor.fetchone()[0]

        # Average salary
        cursor.execute("SELECT AVG(salary) FROM employees")
        val = cursor.fetchone()[0]
        stats["avg_salary"] = round(val, 2) if val is not None else 0.0

        # Total departments
        cursor.execute("SELECT COUNT(*) FROM departments")
        stats["total_departments"] = cursor.fetchone()[0]

        # Newest employee (based on hire date descending, then id descending)
        cursor.execute("""
        SELECT first_name, last_name, hire_date 
        FROM employees 
        ORDER BY hire_date DESC, id DESC 
        LIMIT 1
        """)
        row = cursor.fetchone()
        if row:
            stats["newest_employee"] = f"{row['first_name']} {row['last_name']} ({row['hire_date']})"
        else:
            stats["newest_employee"] = "-"
    except sqlite3.Error as e:
        print(f"Stats query error: {e}")
    finally:
        conn.close()
        
    return stats

def get_recent_hires(limit=5) -> list[dict]:
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        SELECT e.id, e.first_name, e.last_name, e.position, d.name as department_name, e.salary, e.hire_date
        FROM employees e
        JOIN departments d ON e.department_id = d.id
        ORDER BY e.hire_date DESC, e.id DESC
        LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print(f"Recent hires error: {e}")
        return []
    finally:
        conn.close()
