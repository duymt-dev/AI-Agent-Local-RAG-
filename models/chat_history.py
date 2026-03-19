from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class ChatHistory(BaseModel):
    
    def __init__(self, question, answer, id=None):
        self.id = id
        self.question = question
        self.answer = answer
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_chat_history 
                SET question = ?, answer = ?, updated_at = ?
                WHERE id = ?
            ''', (self.question, self.answer, get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_chat_history (question, answer, updated_at)
                VALUES (?, ?, ?)
            ''', (self.question, self.answer, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    def delete(self):
        if not self.id:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tbl_chat_history WHERE id = ?', (self.id,))
        conn.commit()
        conn.close()
        return True
    
    @classmethod
    def find_by_id(cls, chat_id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_chat_history WHERE id = ?', (chat_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            chat_history = cls(
                question=row['question'],
                answer=row['answer'],
                id=row['id']
            )
            chat_history.updated_at = row['updated_at']
            return chat_history
        return None
    
    @classmethod
    def get_all(cls, limit=None, offset=0):
        conn = cls.get_connection()
        cursor = conn.cursor()
        
        if limit:
            cursor.execute('''
                SELECT * FROM tbl_chat_history 
                ORDER BY updated_at DESC 
                LIMIT ? OFFSET ?
            ''', (limit, offset))
        else:
            cursor.execute('''
                SELECT * FROM tbl_chat_history 
                ORDER BY updated_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        chat_histories = []
        for row in rows:
            chat_history = cls(
                question=row['question'],
                answer=row['answer'],
                id=row['id']
            )
            chat_history.updated_at = row['updated_at']
            chat_histories.append(chat_history)
        
        return chat_histories
    
    @classmethod
    def get_recent(cls, limit=10):
        """Lấy lịch sử trò chuyện gần nhất"""
        return cls.get_all(limit=limit)
    
    @classmethod
    def clear_all(cls):
        """Xóa tất cả lịch sử trò chuyện"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tbl_chat_history')
        conn.commit()
        conn.close()
        return True
    
    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'updated_at': self.updated_at,
            'timestamp': self.updated_at.split(' ')[1] if self.updated_at and ' ' in self.updated_at else self.updated_at
        }

