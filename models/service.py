from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class Service(BaseModel):

    def __init__(self, service_name, id=None):
        self.id = id
        self.service_name = service_name
        self.created_at = None
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_services 
                SET service_name=?, updated_at=?
                WHERE id=?
            ''', (self.service_name, get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_services (service_name, created_at, updated_at)
                VALUES (?, ?, ?)
            ''', (self.service_name, now, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    @classmethod
    def find_by_id(cls, id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_services WHERE id=?', (id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            service = cls(row['service_name'], row['id'])
            service.created_at = row['created_at']
            service.updated_at = row['updated_at']
            return service
        return None
    
    @classmethod
    def find_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_services ORDER BY service_name')
        rows = cursor.fetchall()
        conn.close()
        
        services = []
        for row in rows:
            service = cls(row['service_name'], row['id'])
            service.created_at = row['created_at']
            service.updated_at = row['updated_at']
            services.append(service)
        return services
    
    def to_dict(self):
        return {
            'id': self.id,
            'service_name': self.service_name,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def __repr__(self):
        return f'<Service {self.service_name}>'
