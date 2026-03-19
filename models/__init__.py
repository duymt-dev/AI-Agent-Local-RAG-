import sqlite3
import os


class BaseModel:
    """Base model class with database connection methods"""
    
    @staticmethod
    def get_connection():
        """Get database connection"""
        db_path = os.path.join("database", "coopbank.db")
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn