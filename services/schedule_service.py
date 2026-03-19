import sqlite3
from datetime import datetime
from models.schedule import Schedule
from models.customer import Customer
from services.email_service import EmailService
from utils.debug_logger import log
from utils.datetime_helper import get_vietnam_now_str


class ScheduleService:
    def __init__(self):
        self.db_path = "database/coopbank.db"
        self.email_service = EmailService()  # Thêm email service
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_appointment(self, appointment_data):
        """
        Tạo lịch hẹn mới với transaction
        appointment_data: {
            'appointment_date': '2024-01-15',
            'other_info': 'Thông tin bổ sung',
            'work_unit_id': 1,
            'officer_name': 'Nguyễn Văn B',
            'appointment_time': '10:00',
            'customer_name': 'Nguyễn Văn A',
            'customer_phone': '0123456789'
        }
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Bắt đầu transaction
            cursor.execute('BEGIN TRANSACTION')
            
            # Tạo Schedule trước
            schedule = Schedule(
                appointment_date=appointment_data['appointment_date'],
                other_info=appointment_data.get('other_info'),
                work_unit_id=appointment_data.get('work_unit_id'),
                officer_name=appointment_data.get('officer_name'),
                appointment_time=appointment_data.get('appointment_time'),
            )
            
            # Lưu Schedule và lấy ID
            cursor.execute('''
                INSERT INTO tbl_schedules (appointment_date, other_info, work_unit_id, officer_name, appointment_time, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                schedule.appointment_date,
                schedule.other_info,
                schedule.work_unit_id,
                schedule.officer_name,
                schedule.appointment_time,
                get_vietnam_now_str(),
                get_vietnam_now_str()
            ))
            
            schedule_id = cursor.lastrowid
            
            # Tạo Customer với schedule_id
            customer = Customer(
                customer_name=appointment_data['customer_name'],
                customer_phone=appointment_data.get('customer_phone'),
                schedule_id=schedule_id
            )
            
            # Lưu Customer
            cursor.execute('''
                INSERT INTO tbl_customer (customer_name, customer_phone, schedule_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                customer.customer_name,
                customer.customer_phone,
                customer.schedule_id,
                get_vietnam_now_str(),
                get_vietnam_now_str()
            ))
            
            # Commit transaction
            conn.commit()
            
            # Gửi email thông báo sau khi tạo thành công
            try:
                log("Sending email notification for new appointment")
                self.email_service.send_appointment_notification({
                    'customer_name': appointment_data['customer_name'],
                    'customer_phone': appointment_data.get('customer_phone'),
                    'appointment_date': appointment_data['appointment_date'],
                    'other_info': appointment_data.get('other_info')
                })
                log("Email notification sent successfully")
            except Exception as email_error:
                # Log lỗi email nhưng không rollback transaction
                log(f"Email notification failed: {str(email_error)}", 'WARNING')
            
            return {
                'schedule_id': schedule_id,
                'customer_id': cursor.lastrowid,
                'message': 'Lịch hẹn đã được tạo thành công'
            }
            
        except Exception as e:
            # Rollback nếu có lỗi
            conn.rollback()
            raise Exception(f"Lỗi khi tạo lịch hẹn: {str(e)}")
        
        finally:
            conn.close()
    
    def get_appointment_by_id(self, appointment_id):
        """Lấy thông tin lịch hẹn theo ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT s.*, c.customer_name, c.customer_phone
                FROM tbl_schedules s
                LEFT JOIN tbl_customer c ON s.id = c.schedule_id
                WHERE s.id = ?
            ''', (appointment_id,))
            
            row = cursor.fetchone()
            if row:
                return {
                    'id': row['id'],
                    'appointment_date': row['appointment_date'],
                    'other_info': row['other_info'],
                    'work_unit_id': row.get('work_unit_id'),
                    'officer_name': row.get('officer_name'),
                    'appointment_time': row.get('appointment_time'),
                    'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                }
            return None
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy thông tin lịch hẹn: {str(e)}")
        
        finally:
            conn.close()
    
    def get_all_appointments(self):
        """Lấy danh sách tất cả lịch hẹn"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT s.*, c.customer_name, c.customer_phone
                FROM tbl_schedules s
                LEFT JOIN tbl_customer c ON s.id = c.schedule_id
                ORDER BY s.appointment_date DESC
            ''')
            
            rows = cursor.fetchall()
            appointments = []
            
            for row in rows:
                appointments.append({
                    'id': row['id'],
                    'appointment_date': row['appointment_date'],
                    'other_info': row['other_info'],
                    'work_unit_id': row.get('work_unit_id'),
                    'officer_name': row.get('officer_name'),
                    'appointment_time': row.get('appointment_time'),
                    'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return appointments
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy danh sách lịch hẹn: {str(e)}")
        
        finally:
            conn.close()
    
    def update_appointment(self, appointment_id, appointment_data):
        """Cập nhật lịch hẹn"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Bắt đầu transaction
            cursor.execute('BEGIN TRANSACTION')
            
            # Cập nhật Schedule
            cursor.execute('''
                UPDATE tbl_schedules 
                SET appointment_date=?, other_info=?, work_unit_id=?, officer_name=?, appointment_time=?, updated_at=?
                WHERE id=?
            ''', (
                appointment_data.get('appointment_date'),
                appointment_data.get('other_info'),
                appointment_data.get('work_unit_id'),
                appointment_data.get('officer_name'),
                appointment_data.get('appointment_time'),
                get_vietnam_now_str(),
                appointment_id
            ))
            
            # Cập nhật Customer nếu có thông tin customer
            if any(key in appointment_data for key in ['customer_name', 'customer_phone']):
                cursor.execute('''
                    UPDATE tbl_customer 
                    SET customer_name=?, customer_phone=?, updated_at=?
                    WHERE schedule_id=?
                ''', (
                    appointment_data.get('customer_name'),
                    appointment_data.get('customer_phone'),
                    get_vietnam_now_str(),
                    appointment_id
                ))
            
            # Commit transaction
            conn.commit()
            
            return {'message': 'Lịch hẹn đã được cập nhật thành công'}
            
        except Exception as e:
            # Rollback nếu có lỗi
            conn.rollback()
            raise Exception(f"Lỗi khi cập nhật lịch hẹn: {str(e)}")
        
        finally:
            conn.close()
    
    def delete_appointment(self, appointment_id):
        """Xóa lịch hẹn"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Bắt đầu transaction
            cursor.execute('BEGIN TRANSACTION')
            
            # Xóa Customer trước (foreign key constraint)
            cursor.execute('DELETE FROM tbl_customer WHERE schedule_id = ?', (appointment_id,))
            
            # Xóa Schedule
            cursor.execute('DELETE FROM tbl_schedules WHERE id = ?', (appointment_id,))
            
            # Commit transaction
            conn.commit()
            
            return {'message': 'Lịch hẹn đã được xóa thành công'}
            
        except Exception as e:
            # Rollback nếu có lỗi
            conn.rollback()
            raise Exception(f"Lỗi khi xóa lịch hẹn: {str(e)}")
        
        finally:
            conn.close()
    
    def get_appointments_by_date(self, date):
        """Lấy lịch hẹn theo ngày"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT s.*, c.customer_name, c.customer_phone
                FROM tbl_schedules s
                LEFT JOIN tbl_customer c ON s.id = c.schedule_id
                WHERE DATE(s.appointment_date) = ?
                ORDER BY s.appointment_date ASC
            ''', (date,))
            
            rows = cursor.fetchall()
            appointments = []
            
            for row in rows:
                appointments.append({
                    'id': row['id'],
                    'appointment_date': row['appointment_date'],
                    'other_info': row['other_info'],
                    'work_unit_id': row.get('work_unit_id'),
                    'officer_name': row.get('officer_name'),
                    'appointment_time': row.get('appointment_time'),
                    'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return appointments
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy lịch hẹn theo ngày: {str(e)}")
        
        finally:
            conn.close()
