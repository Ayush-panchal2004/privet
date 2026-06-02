import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "sessions.db"

def init_db():
    """Initializes the SQLite database with necessary tables."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Chat History Table
    c.execute('''CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    content TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')

    # User Profile Table
    c.execute('''CREATE TABLE IF NOT EXISTS user_profiles (
                    session_id TEXT PRIMARY KEY,
                    academic_level TEXT,
                    learning_style TEXT,
                    current_goal TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    
    conn.commit()
    conn.close()
    print(f"[DB] Database initialized at {DB_PATH}")

def save_message(session_id, role, content):
    """Saves a message to the chat history."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO chat_history (session_id, role, content) VALUES (?, ?, ?)",
              (session_id, role, content))
    conn.commit()
    conn.close()

def get_chat_history(session_id):
    """Retrieves chat history for a session."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def save_user_profile(session_id, academic_level, learning_style, current_goal):
    """Saves or updates a user profile."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO user_profiles (session_id, academic_level, learning_style, current_goal)
                 VALUES (?, ?, ?, ?)''', (session_id, academic_level, learning_style, current_goal))
    conn.commit()
    conn.close()

def get_user_profile(session_id):
    """Retrieves a user profile."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM user_profiles WHERE session_id = ?", (session_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None
