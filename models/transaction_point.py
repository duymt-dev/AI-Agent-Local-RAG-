from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class TransactionPoint(BaseModel):

    def __init__(self, point_name, point_address=None, point_phone=None, id=None):
        self.id = id
        self.point_name = point_name
        self.point_address = point_address
        self.point_phone = point_phone
        self.created_at = None
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_transaction_points 
                SET point_name=?, point_address=?, point_phone=?, updated_at=?
                WHERE id=?
            ''', (self.point_name, self.point_address, self.point_phone, get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_transaction_points (point_name, point_address, point_phone, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.point_name, self.point_address, self.point_phone, now, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    @classmethod
    def find_by_id(cls, id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_transaction_points WHERE id=?', (id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            tp = cls(row['point_name'], row['point_address'], row['point_phone'], row['id'])
            tp.created_at = row['created_at']
            tp.updated_at = row['updated_at']
            return tp
        return None
    
    @classmethod
    def find_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_transaction_points ORDER BY point_name')
        rows = cursor.fetchall()
        conn.close()
        
        transaction_points = []
        for row in rows:
            tp = cls(row['point_name'], row['point_address'], row['point_phone'], row['id'])
            tp.created_at = row['created_at']
            tp.updated_at = row['updated_at']
            transaction_points.append(tp)
        return transaction_points
    
    def to_dict(self):
        return {
            'id': self.id,
            'point_name': self.point_name,
            'point_address': self.point_address,
            'point_phone': self.point_phone,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def __repr__(self):
        return f'<TransactionPoint {self.point_name}>'
