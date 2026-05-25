import hashlib
from database import get_db_connection

def verify_credentials(username, password) -> bool:
    """
    Verifies username and password against the database.
    Password is hashed with SHA-256 as specified in the PRD.
    """
    if not username or not password:
        return False
        
    password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username.strip(), password_hash)
        )
        user = cursor.fetchone()
        return user is not None
    except Exception as e:
        print(f"Auth error: {e}")
        return False
    finally:
        conn.close()
