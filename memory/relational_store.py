import sqlite3
from pathlib import Path
from loguru import logger
from config.settings import STORAGE_DIR

RELATIONAL_DB_PATH = STORAGE_DIR / "relational_memory.db"

class RelationalStore:
    """
    Handles SQLite operations for Chat, Tasks, Workflows, and Tool History.
    """
    def __init__(self):
        RELATIONAL_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(RELATIONAL_DB_PATH) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    start_time TEXT,
                    end_time TEXT,
                    status TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    timestamp TEXT,
                    role TEXT,
                    content TEXT,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    workflow_id TEXT,
                    description TEXT,
                    status TEXT,
                    created_at TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tool_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    timestamp TEXT,
                    tool_name TEXT,
                    args TEXT,
                    result TEXT,
                    success BOOLEAN,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                )
            ''')
            
            conn.commit()

    def save_message(self, session_id: str, role: str, content: str, timestamp: str):
        with sqlite3.connect(RELATIONAL_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO messages (session_id, timestamp, role, content)
                VALUES (?, ?, ?, ?)
            ''', (session_id, timestamp, role, content))
            conn.commit()
            
    def get_messages(self, session_id: str, limit: int = 50) -> list:
        with sqlite3.connect(RELATIONAL_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT role, content, timestamp FROM messages 
                WHERE session_id = ? ORDER BY id DESC LIMIT ?
            ''', (session_id, limit))
            # Return in chronological order
            return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in reversed(cursor.fetchall())]

relational_store = RelationalStore()
