from .models import get_db_connection

def execute_query(query, params=(), commit=False):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
            return cursor.lastrowid
        return cursor.fetchall()
    finally:
        conn.close()

def get_user(user_id):
    res = execute_query("SELECT * FROM users WHERE id = ?", (user_id,))
    return res[0] if res else None

def create_user(user_id, role='Employee'):
    execute_query("INSERT OR IGNORE INTO users (id, role) VALUES (?, ?)", (user_id, role), commit=True)

def log_action(user_id, action):
    execute_query("INSERT INTO logs (user_id, action) VALUES (?, ?)", (user_id, action), commit=True)
