from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class Evaluation(BaseModel):
    
    def __init__(self, customer_name, phone,
                 rating_ai_features=None, rating_ai_answer=None, rating_ai_response_time=None,
                 comment=None, id=None):
        self.id = id
        self.customer_name = customer_name
        self.phone = phone
        self.comment = comment
        self.rating_ai_features = rating_ai_features
        self.rating_ai_answer = rating_ai_answer
        self.rating_ai_response_time = rating_ai_response_time
        self.created_at = None
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_evaluation 
                SET customer_name = ?, phone = ?, comment = ?,
                    rating_ai_features = ?, rating_ai_answer = ?, rating_ai_response_time = ?, updated_at = ?
                WHERE id = ?
            ''', (self.customer_name, self.phone, self.comment,
                  self.rating_ai_features, self.rating_ai_answer, self.rating_ai_response_time,
                  get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_evaluation (
                    customer_name, phone, comment,
                    rating_ai_features, rating_ai_answer, rating_ai_response_time,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.customer_name, self.phone, self.comment,
                  self.rating_ai_features, self.rating_ai_answer, self.rating_ai_response_time,
                  now, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    def delete(self):
        if not self.id:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tbl_evaluation WHERE id = ?', (self.id,))
        conn.commit()
        conn.close()
        return True
    
    @classmethod
    def find_by_id(cls, evaluation_id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_evaluation WHERE id = ?', (evaluation_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            evaluation = cls(
                customer_name=row['customer_name'],
                phone=row['phone'],
                rating_ai_features=row.get('rating_ai_features'),
                rating_ai_answer=row.get('rating_ai_answer'),
                rating_ai_response_time=row.get('rating_ai_response_time'),
                comment=row['comment'],
                id=row['id']
            )
            evaluation.created_at = row['created_at']
            evaluation.updated_at = row['updated_at']
            return evaluation
        return None
    
    @classmethod
    def get_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM tbl_evaluation
            ORDER BY created_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        evaluations = []
        for row in rows:
            evaluation = cls(
                customer_name=row['customer_name'],
                phone=row['phone'],
                rating_ai_features=row.get('rating_ai_features'),
                rating_ai_answer=row.get('rating_ai_answer'),
                rating_ai_response_time=row.get('rating_ai_response_time'),
                comment=row['comment'],
                id=row['id']
            )
            evaluation.created_at = row['created_at']
            evaluation.updated_at = row['updated_at']
            evaluations.append(evaluation)
        
        return evaluations
    
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'phone': self.phone,
            'comment': self.comment,
            'rating_ai_features': self.rating_ai_features,
            'rating_ai_answer': self.rating_ai_answer,
            'rating_ai_response_time': self.rating_ai_response_time,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
