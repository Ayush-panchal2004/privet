import sqlite3
import json
from datetime import datetime

DB_NAME = "sessions.db"

def init_db():
    """Initialize the database with chat_history AND profiles tables."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Critical for accessing columns by name
    cursor = conn.cursor()
    
    # 1. Chat History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. User Profiles Table (The Persona Memory)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_profiles (
            session_id TEXT PRIMARY KEY,
            academic_level TEXT,
            learning_style TEXT,
            current_goal TEXT,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# --- CHAT FUNCTIONS ---
def save_message(session_id, role, content):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO chat_history (session_id, role, content)
        VALUES (?, ?, ?)
    ''', (session_id, role, content))
    conn.commit()
    conn.close()

def get_chat_history(session_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT role, content FROM chat_history
        WHERE session_id = ?
        ORDER BY timestamp ASC
    ''', (session_id,))
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for row in rows:
        history.append({
            "role": row["role"], 
            "content": row["content"]
        })
    return history

# --- PROFILE FUNCTIONS ---
def save_user_profile(session_id, level, style, goal):
    """Saves or updates the user's learning persona."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO user_profiles (session_id, academic_level, learning_style, current_goal)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET
            academic_level=excluded.academic_level,
            learning_style=excluded.learning_style,
            current_goal=excluded.current_goal,
            last_updated=CURRENT_TIMESTAMP
    ''', (session_id, level, style, goal))
    conn.commit()
    conn.close()

def get_user_profile(session_id):
    """Retrieves the profile if it exists."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM user_profiles WHERE session_id = ?', (session_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "academic_level": row["academic_level"],
            "learning_style": row["learning_style"],
            "current_goal": row["current_goal"]
        }
    return None