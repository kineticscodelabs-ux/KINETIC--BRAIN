import sqlite3
import datetime
import hashlib
from pathlib import Path
from loguru import logger
from config.settings import STORAGE_DIR

AUDIT_DB_PATH = STORAGE_DIR / "security_audit.db"

class AuditLogger:
    def __init__(self):
        # Ensure directory exists
        AUDIT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(AUDIT_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    user TEXT,
                    command TEXT,
                    command_hash TEXT,
                    threat_tier TEXT,
                    approved BOOLEAN,
                    mode TEXT
                )
            ''')
            conn.commit()

    def get_command_hash(self, command: str) -> str:
        return hashlib.sha256(command.encode('utf-8')).hexdigest()

    def log_action(self, user: str, command: str, threat_tier: str, approved: bool, mode: str):
        command_hash = self.get_command_hash(command)
        timestamp = datetime.datetime.now().isoformat()
        
        with sqlite3.connect(AUDIT_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO audit_logs (timestamp, user, command, command_hash, threat_tier, approved, mode)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (timestamp, user, command, command_hash, threat_tier, approved, mode))
            conn.commit()
            
        logger.debug(f"Audit log saved: {command_hash[:8]} -> Approved: {approved}")

    def was_executed_recently(self, command: str, seconds: int = 30) -> bool:
        """Replay Protection: Checks if the exact command was approved recently."""
        command_hash = self.get_command_hash(command)
        threshold_time = (datetime.datetime.now() - datetime.timedelta(seconds=seconds)).isoformat()
        
        with sqlite3.connect(AUDIT_DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT count(*) FROM audit_logs 
                WHERE command_hash = ? AND approved = 1 AND timestamp > ?
            ''', (command_hash, threshold_time))
            count = cursor.fetchone()[0]
            
        return count > 0

audit_logger = AuditLogger()
