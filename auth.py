import sqlite3
import bcrypt
import streamlit as st
from datetime import datetime, timedelta
import os

def init_auth_db():
    """Initialize authentication database without creating default users."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login TEXT,
            failed_attempts INTEGER DEFAULT 0,
            locked_until TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def create_initial_admin(username, password):
    """Create the initial admin user. Should only be called during setup."""
    if not username or not password or len(password) < 12:
        raise ValueError("Admin password must be at least 12 characters long")
        
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Check if any admin users exist
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'Administrateur'")
    admin_count = cursor.fetchone()[0]
    
    if admin_count > 0:
        conn.close()
        raise ValueError("An admin user already exists. Use the admin interface to create additional users.")
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, created_at)
            VALUES (?, ?, ?, ?)
        ''', (username, password_hash, 'Administrateur', datetime.now().isoformat()))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        raise ValueError("Username already exists")

def authenticate_user(username, password):
    """Authenticate user with lockout protection."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Check if user exists and get details
    cursor.execute('''
        SELECT id, username, password_hash, role, failed_attempts, locked_until
        FROM users WHERE username = ?
    ''', (username,))
    
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return None
    
    user_id, db_username, password_hash, role, failed_attempts, locked_until = user
    
    # Check if account is locked
    if locked_until:
        lock_time = datetime.fromisoformat(locked_until)
        if datetime.now() < lock_time:
            conn.close()
            return None
    
    # Verify password
    if bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8')):
        # Reset failed attempts and update last login
        cursor.execute('''
            UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login = ?
            WHERE id = ?
        ''', (datetime.now().isoformat(), user_id))
        conn.commit()
        conn.close()
        
        return {
            'id': user_id,
            'username': db_username,
            'role': role
        }
    else:
        # Increment failed attempts
        new_failed_attempts = failed_attempts + 1
        locked_until_time = None
        
        # Lock account after 5 failed attempts for 30 minutes
        if new_failed_attempts >= 5:
            locked_until_time = (datetime.now() + timedelta(minutes=30)).isoformat()
        
        cursor.execute('''
            UPDATE users SET failed_attempts = ?, locked_until = ?
            WHERE id = ?
        ''', (new_failed_attempts, locked_until_time, user_id))
        conn.commit()
        conn.close()
        
        return None

def register_failed_attempt():
    """Register a failed login attempt for rate limiting."""
    if 'failed_attempts' not in st.session_state:
        st.session_state.failed_attempts = 0
    
    st.session_state.failed_attempts += 1

def is_locked_out():
    """Check if the current session is locked out."""
    if 'failed_attempts' not in st.session_state:
        return False
    
    return st.session_state.failed_attempts >= 5

def check_session():
    """Check if user session is valid."""
    return st.session_state.get('authenticated', False) and st.session_state.get('user_id')

def logout_user():
    """Logout user and clear session."""
    for key in ['authenticated', 'user_id', 'username', 'role', 'session_start']:
        if key in st.session_state:
            del st.session_state[key]

def create_user(username, password, role):
    """Create a new user account (admin only)."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, created_at)
            VALUES (?, ?, ?, ?)
        ''', (username, password_hash, role, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def check_admin_exists():
    """Check if any admin user exists in the database."""
    try:
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'Administrateur'")
        admin_count = cursor.fetchone()[0]
        conn.close()
        return admin_count > 0
    except sqlite3.Error:
        return False

# Initialize auth database when module is imported (no default users)
init_auth_db()
