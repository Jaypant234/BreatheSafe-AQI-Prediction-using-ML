"""
Database Migration Script
Fixes the database schema to match the new authentication system
"""
import sqlite3
import os
import hashlib
import secrets

DB_PATH = "users.db"

def hash_password(password: str, salt: str = None):
    """Hash password with salt"""
    if salt is None:
        salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return pwd_hash.hex(), salt

def backup_database():
    """Backup existing database"""
    if os.path.exists(DB_PATH):
        backup_path = f"{DB_PATH}.backup"
        import shutil
        shutil.copy2(DB_PATH, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        return True
    return False

def migrate_database():
    """Migrate database to new schema"""
    print("=" * 60)
    print("DATABASE MIGRATION SCRIPT")
    print("=" * 60)
    
    # Check if database exists
    if os.path.exists(DB_PATH):
        print(f"\n📁 Found existing database: {DB_PATH}")
        
        # Backup first
        backup_database()
        
        # Check current schema
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Get current columns
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        print(f"\n📊 Current columns: {columns}")
        
        # Check if we need to migrate
        if 'password_hash' not in columns and 'password' in columns:
            print("\n🔄 Migrating from old schema to new schema...")
            
            # Get all users
            c.execute("SELECT id, username, password, email, full_name, city, age, alert_threshold FROM users")
            users = c.fetchall()
            
            # Create new table with correct schema
            c.execute("DROP TABLE IF EXISTS users_new")
            c.execute('''CREATE TABLE users_new (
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
            
            # Migrate users with hashed passwords
            for user in users:
                user_id, username, password, email, full_name, city, age, threshold = user
                
                # Hash the password
                pwd_hash, salt = hash_password(password)
                
                # Determine role (admin if username is admin)
                role = 'admin' if username == 'admin' else 'user'
                
                c.execute('''INSERT INTO users_new 
                            (id, username, password_hash, salt, email, full_name, role, city, age, alert_threshold, is_active)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)''',
                         (user_id, username, pwd_hash, salt, email, full_name, role, city, age, threshold))
                
                print(f"   ✅ Migrated user: {username}")
            
            # Replace old table with new
            c.execute("DROP TABLE users")
            c.execute("ALTER TABLE users_new RENAME TO users")
            
            conn.commit()
            print("\n✅ Migration completed successfully!")
            
        elif 'password_hash' in columns:
            print("\n✅ Database already has correct schema!")
        
        conn.close()
    
    else:
        print(f"\n📁 No existing database found. Creating new one...")
    
    # Initialize with correct schema
    from utils.auth import init_auth_db
    init_auth_db()
    
    print("\n" + "=" * 60)
    print("✅ DATABASE READY!")
    print("=" * 60)
    print("\nDefault credentials:")
    print("  Admin: admin / admin123")
    print("  Demo:  demo / user123")
    print("\n")

if __name__ == "__main__":
    migrate_database()
