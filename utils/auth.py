"""
Authentication System with Auto-Migration
Handles both old (password) and new (password_hash) database schemas
"""
import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Tuple, Dict
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "users.db")


def hash_password(password: str, salt: str = None) -> Tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return pwd_hash.hex(), salt


def _get_columns(conn) -> list:
    """Return list of column names in users table"""
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    return [row[1] for row in c.fetchall()]


def _migrate_if_needed(conn):
    """
    If the users table exists but uses the old schema (plain 'password' column),
    rename it and rebuild with the correct schema, preserving all rows.
    """
    c = conn.cursor()

    # Check if users table exists at all
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if not c.fetchone():
        return  # Nothing to migrate — fresh DB

    cols = _get_columns(conn)

    if 'password_hash' in cols:
        return  # Already correct schema

    # ── Old schema detected ── migrate ──────────────────────────────────────
    # Fetch every existing user
    # Columns that definitely exist in the old schema:
    select_cols = "id, username"
    has_password  = 'password'   in cols
    has_email     = 'email'      in cols
    has_fullname  = 'full_name'  in cols
    has_city      = 'city'       in cols
    has_age       = 'age'        in cols
    has_threshold = 'alert_threshold' in cols

    if has_password:  select_cols += ", password"
    if has_email:     select_cols += ", email"
    if has_fullname:  select_cols += ", full_name"
    if has_city:      select_cols += ", city"
    if has_age:       select_cols += ", age"
    if has_threshold: select_cols += ", alert_threshold"

    c.execute(f"SELECT {select_cols} FROM users")
    old_rows = c.fetchall()

    # Drop old table and create correct one
    c.execute("DROP TABLE users")
    c.execute('''CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        email TEXT,
        full_name TEXT,
        role TEXT DEFAULT 'user',
        city TEXT,
        age INTEGER,
        alert_threshold INTEGER DEFAULT 150,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP,
        is_active BOOLEAN DEFAULT 1
    )''')

    # Re-insert rows with hashed passwords
    for row in old_rows:
        idx = 0
        user_id  = row[idx]; idx += 1
        username = row[idx]; idx += 1
        plain_pw = row[idx] if has_password  else "changeme"; idx += (1 if has_password  else 0)
        email    = row[idx] if has_email     else None;       idx += (1 if has_email     else 0)
        fullname = row[idx] if has_fullname  else username;   idx += (1 if has_fullname  else 0)
        city     = row[idx] if has_city      else None;       idx += (1 if has_city      else 0)
        age      = row[idx] if has_age       else None;       idx += (1 if has_age       else 0)
        threshold= row[idx] if has_threshold else 150

        pwd_hash, salt = hash_password(plain_pw)
        role = 'admin' if username == 'admin' else 'user'

        c.execute('''INSERT INTO users
                     (id, username, password_hash, salt, email, full_name,
                      role, city, age, alert_threshold, is_active)
                     VALUES (?,?,?,?,?,?,?,?,?,?,1)''',
                  (user_id, username, pwd_hash, salt,
                   email, fullname, role, city, age, threshold))

    conn.commit()


def init_auth_db():
    """Create / migrate the database on every startup"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Run migration BEFORE creating anything new
    _migrate_if_needed(conn)

    # Create users table if it still doesn't exist
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        email TEXT,
        full_name TEXT,
        role TEXT DEFAULT 'user',
        city TEXT,
        age INTEGER,
        alert_threshold INTEGER DEFAULT 150,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP,
        is_active BOOLEAN DEFAULT 1
    )''')

    # Sessions table
    c.execute('''CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        session_token TEXT UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        expires_at TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')

    # Activity log table
    c.execute('''CREATE TABLE IF NOT EXISTS activity_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')

    # User preferences table
    c.execute('''CREATE TABLE IF NOT EXISTS user_preferences (
        user_id INTEGER PRIMARY KEY,
        theme TEXT DEFAULT 'dark',
        notifications_enabled BOOLEAN DEFAULT 1,
        favorite_cities TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')

    # Seed default admin if missing
    c.execute("SELECT id FROM users WHERE username = 'admin'")
    if not c.fetchone():
        pwd_hash, salt = hash_password('admin123')
        c.execute('''INSERT INTO users
                     (username, password_hash, salt, email, full_name, role, city)
                     VALUES (?,?,?,?,?,?,?)''',
                  ('admin', pwd_hash, salt,
                   'admin@breathesafe.com', 'System Administrator', 'admin', 'Delhi'))

    # Seed default demo user if missing
    c.execute("SELECT id FROM users WHERE username = 'demo'")
    if not c.fetchone():
        pwd_hash2, salt2 = hash_password('user123')
        c.execute('''INSERT INTO users
                     (username, password_hash, salt, email, full_name, role, city)
                     VALUES (?,?,?,?,?,?,?)''',
                  ('demo', pwd_hash2, salt2,
                   'demo@breathesafe.com', 'Demo User', 'user', 'Mumbai'))

    conn.commit()
    conn.close()


def authenticate_user(username: str, password: str) -> Tuple[bool, any]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''SELECT id, password_hash, salt, email, full_name, role, city,
                 age, alert_threshold, is_active
                 FROM users WHERE username = ?''', (username,))
    user = c.fetchone()

    if not user:
        conn.close()
        return False, "User not found"

    user_id, stored_hash, salt, email, full_name, role, city, age, threshold, is_active = user

    if not is_active:
        conn.close()
        return False, "Account is disabled"

    pwd_hash, _ = hash_password(password, salt)
    if pwd_hash != stored_hash:
        try:
            c.execute('''INSERT INTO activity_log (user_id, action, details)
                        VALUES (?,?,?)''', (user_id, 'login_failed', 'Invalid password'))
            conn.commit()
        except Exception:
            pass
        conn.close()
        return False, "Invalid password"

    c.execute('UPDATE users SET last_login = ? WHERE id = ?', (datetime.now(), user_id))
    try:
        c.execute('''INSERT INTO activity_log (user_id, action, details)
                    VALUES (?,?,?)''', (user_id, 'login_success', 'User logged in'))
    except Exception:
        pass
    conn.commit()
    conn.close()

    return True, {
        'id': user_id,
        'username': username,
        'email': email,
        'full_name': full_name,
        'role': role,
        'city': city,
        'age': age,
        'alert_threshold': threshold,
    }


def create_user(username: str, password: str, email: str,
                full_name: str, role: str = 'user',
                city: str = None) -> Tuple[bool, str]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('SELECT id FROM users WHERE username = ?', (username,))
    if c.fetchone():
        conn.close()
        return False, "Username already exists"

    if email:
        c.execute('SELECT id FROM users WHERE email = ?', (email,))
        if c.fetchone():
            conn.close()
            return False, "Email already registered"

    pwd_hash, salt = hash_password(password)
    try:
        c.execute('''INSERT INTO users
                     (username, password_hash, salt, email, full_name, role, city)
                     VALUES (?,?,?,?,?,?,?)''',
                  (username, pwd_hash, salt, email, full_name, role, city))
        user_id = c.lastrowid
        c.execute('INSERT INTO user_preferences (user_id) VALUES (?)', (user_id,))
        c.execute('''INSERT INTO activity_log (user_id, action, details)
                    VALUES (?,?,?)''',
                  (user_id, 'account_created', f'New {role} account'))
        conn.commit()
        conn.close()
        return True, "Account created successfully"
    except Exception as e:
        conn.close()
        return False, f"Error: {str(e)}"


def logout_user():
    pass


def get_all_users() -> list:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT id, username, email, full_name, role, city,
                 created_at, last_login, is_active
                 FROM users ORDER BY created_at DESC''')
    rows = c.fetchall()
    conn.close()
    return [{'id': r[0], 'username': r[1], 'email': r[2], 'full_name': r[3],
             'role': r[4], 'city': r[5], 'created_at': r[6],
             'last_login': r[7], 'is_active': r[8]} for r in rows]


def get_user_activity(user_id: int = None, limit: int = 100) -> list:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if user_id:
        c.execute('''SELECT a.id, a.user_id, u.username, a.action, a.details, a.timestamp
                     FROM activity_log a JOIN users u ON a.user_id = u.id
                     WHERE a.user_id = ? ORDER BY a.timestamp DESC LIMIT ?''',
                  (user_id, limit))
    else:
        c.execute('''SELECT a.id, a.user_id, u.username, a.action, a.details, a.timestamp
                     FROM activity_log a JOIN users u ON a.user_id = u.id
                     ORDER BY a.timestamp DESC LIMIT ?''', (limit,))
    rows = c.fetchall()
    conn.close()
    return [{'id': r[0], 'user_id': r[1], 'username': r[2],
             'action': r[3], 'details': r[4], 'timestamp': r[5]} for r in rows]


def update_user(user_id: int, **kwargs) -> Tuple[bool, str]:
    allowed = ['email', 'full_name', 'city', 'age', 'alert_threshold', 'role', 'is_active']
    updates = [(k, v) for k, v in kwargs.items() if k in allowed]
    if not updates:
        return False, "No valid fields to update"
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        sql = f"UPDATE users SET {', '.join(k+' = ?' for k,_ in updates)} WHERE id = ?"
        c.execute(sql, [v for _, v in updates] + [user_id])
        conn.commit()
        conn.close()
        return True, "Updated successfully"
    except Exception as e:
        conn.close()
        return False, str(e)


def delete_user(user_id: int) -> Tuple[bool, str]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('UPDATE users SET is_active = 0 WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True, "User deactivated"
    except Exception as e:
        conn.close()
        return False, str(e)


def get_user_stats() -> Dict:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
    total_users = c.fetchone()[0]

    week_ago = datetime.now() - timedelta(days=7)
    c.execute('SELECT COUNT(*) FROM users WHERE created_at > ? AND is_active = 1', (week_ago,))
    new_users = c.fetchone()[0]

    c.execute('SELECT COUNT(*) FROM users WHERE last_login > ? AND is_active = 1', (week_ago,))
    active_users = c.fetchone()[0]

    c.execute('SELECT role, COUNT(*) FROM users WHERE is_active = 1 GROUP BY role')
    users_by_role = dict(c.fetchall())

    c.execute('''SELECT city, COUNT(*) as cnt FROM users
                 WHERE is_active = 1 AND city IS NOT NULL
                 GROUP BY city ORDER BY cnt DESC LIMIT 10''')
    users_by_city = dict(c.fetchall())

    try:
        c.execute('SELECT COUNT(*) FROM activity_log WHERE timestamp > ?', (week_ago,))
        recent_activity = c.fetchone()[0]
    except Exception:
        recent_activity = 0

    conn.close()
    return {
        'total_users': total_users,
        'new_users': new_users,
        'active_users': active_users,
        'users_by_role': users_by_role,
        'users_by_city': users_by_city,
        'recent_activity': recent_activity,
    }


def log_activity(user_id: int, action: str, details: str = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO activity_log (user_id, action, details) VALUES (?,?,?)',
                  (user_id, action, details))
        conn.commit()
    except Exception:
        pass
    conn.close()


def update_user_profile(username: str, age: int, city: str,
                        alert_threshold: int, health_conditions: str = "") -> Tuple[bool, str]:
    """Update profile fields for a given username (used by profile page)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        # Add health_conditions column if it doesn't exist yet
        existing_cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
        if 'health_conditions' not in existing_cols:
            c.execute("ALTER TABLE users ADD COLUMN health_conditions TEXT DEFAULT ''")

        c.execute('''UPDATE users
                     SET age = ?, city = ?, alert_threshold = ?, health_conditions = ?
                     WHERE username = ?''',
                  (age, city, alert_threshold, health_conditions, username))
        conn.commit()
        conn.close()
        return True, "Profile updated"
    except Exception as e:
        conn.close()
        return False, str(e)
