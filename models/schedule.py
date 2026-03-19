from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str

class Schedule(BaseModel):
    
    def __init__(self, appointment_date, other_info=None, work_unit_id=None,
                 officer_name=None, appointment_time=None, id=None):
        self.id = id
        self.appointment_date = appointment_date
        self.other_info = other_info
        self.work_unit_id = work_unit_id
        self.officer_name = officer_name
        self.appointment_time = appointment_time
        self.created_at = None
        self.updated_at = None
    
    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if self.id:
            cursor.execute('''
                UPDATE tbl_schedules 
                SET appointment_date=?, other_info=?, work_unit_id=?, officer_name=?, appointment_time=?, updated_at=?
                WHERE id=?
            ''', (self.appointment_date, self.other_info, 
                  self.work_unit_id, self.officer_name, self.appointment_time,
                  get_vietnam_now_str(), self.id))
        else:
            now = get_vietnam_now_str()
            cursor.execute('''
                INSERT INTO tbl_schedules (appointment_date, other_info, work_unit_id, officer_name, appointment_time, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (self.appointment_date, self.other_info, self.work_unit_id,
                  self.officer_name, self.appointment_time, now, now))
            self.id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return self
    
    @classmethod
    def find_by_id(cls, id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_schedules WHERE id=?', (id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            schedule = cls(row['appointment_date'], row['other_info'], 
                          row['work_unit_id'],
                          row.get('officer_name'), row.get('appointment_time'),
                          row['id'])
            schedule.created_at = row['created_at']
            schedule.updated_at = row['updated_at']
            return schedule
        return None
    
    @classmethod
    def find_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_schedules ORDER BY appointment_date DESC')
        rows = cursor.fetchall()
        conn.close()
        
        schedules = []
        for row in rows:
            schedule = cls(row['appointment_date'], row['other_info'], 
                          row['work_unit_id'],
                          row.get('officer_name'), row.get('appointment_time'),
                          row['id'])
            schedule.created_at = row['created_at']
            schedule.updated_at = row['updated_at']
            schedules.append(schedule)
        return schedules
    
    def to_dict(self):
        return {
            'id': self.id,
            'appointment_date': self.appointment_date,
            'other_info': self.other_info,
            'officer_name': self.officer_name,
            'appointment_time': self.appointment_time,
            'work_unit_id': self.work_unit_id,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def __repr__(self):
        return f'<Schedule {self.id} - {self.appointment_date}>'
