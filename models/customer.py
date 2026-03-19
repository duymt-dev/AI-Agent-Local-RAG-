from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class Customer(BaseModel):
    
    def __init__(self, customer_name, customer_phone=None, schedule_id=None, id=None):
        self.id = id
        self.customer_name = customer_name
        self.customer_phone = customer_phone
        self.schedule_id = schedule_id
        self.created_at = None
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_customer 
                SET customer_name=?, customer_phone=?, schedule_id=?, updated_at=?
                WHERE id=?
            ''', (self.customer_name, self.customer_phone, 
                  self.schedule_id, get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_customer (customer_name, customer_phone, schedule_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.customer_name, self.customer_phone, self.schedule_id, now, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    def delete(self):
        if self.id:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tbl_customer WHERE id=?', (self.id,))
            conn.commit()
            conn.close()
    
    @classmethod
    def find_by_id(cls, id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_customer WHERE id=?', (id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            customer = cls(row['customer_name'], row['customer_phone'], 
                          row['schedule_id'], row['id'])
            customer.created_at = row['created_at']
            customer.updated_at = row['updated_at']
            return customer
        return None
    
    @classmethod
    def find_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_customer ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        customers = []
        for row in rows:
            customer = cls(row['customer_name'], row['customer_phone'], 
                          row['schedule_id'], row['id'])
            customer.created_at = row['created_at']
            customer.updated_at = row['updated_at']
            customers.append(customer)
        return customers
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'customer_phone': self.customer_phone,
            'schedule_id': self.schedule_id,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def __repr__(self):
        return f'<Customer {self.customer_name}>'
