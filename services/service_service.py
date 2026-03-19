import sqlite3
from datetime import datetime
from models.service import Service
from utils.datetime_helper import get_vietnam_now_str


class ServiceService:
    def __init__(self):
        self.db_path = "database/coopbank.db"
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_service(self, service_data):
        """
        Tạo service mới
        service_data: {
            'service_name': 'Tên dịch vụ'
        }
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            service = Service(
                service_name=service_data['service_name']
            )
            
            cursor.execute('''
                INSERT INTO tbl_services (service_name, created_at, updated_at)
                VALUES (?, ?, ?)
            ''', (
                service.service_name,
                get_vietnam_now_str(),
                get_vietnam_now_str()
            ))
            
            service_id = cursor.lastrowid
            conn.commit()
            
            return {
                'id': service_id,
                'service_name': service.service_name,
                'message': 'Dịch vụ đã được tạo thành công'
            }
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi tạo dịch vụ: {str(e)}")
        
        finally:
            conn.close()
    
    def get_service_by_id(self, service_id):
        """Lấy thông tin service theo ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tbl_services WHERE id = ?', (service_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'id': row['id'],
                    'service_name': row['service_name'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                }
            return None
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy thông tin dịch vụ: {str(e)}")
        
        finally:
            conn.close()
    
    def get_all_services(self):
        """Lấy danh sách tất cả services"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tbl_services ORDER BY service_name ASC')
            rows = cursor.fetchall()
            services = []
            
            for row in rows:
                services.append({
                    'id': row['id'],
                    'service_name': row['service_name'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return services
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy danh sách dịch vụ: {str(e)}")
        
        finally:
            conn.close()
    
    def update_service(self, service_id, service_data):
        """Cập nhật service"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE tbl_services 
                SET service_name=?, updated_at=?
                WHERE id=?
            ''', (
                service_data.get('service_name'),
                get_vietnam_now_str(),
                service_id
            ))
            
            if cursor.rowcount == 0:
                raise Exception("Không tìm thấy dịch vụ để cập nhật")
            
            conn.commit()
            return {'message': 'Dịch vụ đã được cập nhật thành công'}
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi cập nhật dịch vụ: {str(e)}")
        
        finally:
            conn.close()
    
    def delete_service(self, service_id):
        """Xóa service"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Kiểm tra xem service có đang được sử dụng không
            cursor.execute('SELECT COUNT(*) as count FROM tbl_schedules WHERE service_id = ?', (service_id,))
            result = cursor.fetchone()
            
            if result['count'] > 0:
                raise Exception("Không thể xóa dịch vụ này vì đang có lịch hẹn sử dụng")
            
            cursor.execute('DELETE FROM tbl_services WHERE id = ?', (service_id,))
            
            if cursor.rowcount == 0:
                raise Exception("Không tìm thấy dịch vụ để xóa")
            
            conn.commit()
            return {'message': 'Dịch vụ đã được xóa thành công'}
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi xóa dịch vụ: {str(e)}")
        
        finally:
            conn.close()
    
    def search_services(self, keyword):
        """Tìm kiếm services theo tên"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM tbl_services 
                WHERE service_name LIKE ? 
                ORDER BY service_name ASC
            ''', (f'%{keyword}%',))
            
            rows = cursor.fetchall()
            services = []
            
            for row in rows:
                services.append({
                    'id': row['id'],
                    'service_name': row['service_name'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return services
            
        except Exception as e:
            raise Exception(f"Lỗi khi tìm kiếm dịch vụ: {str(e)}")
        
        finally:
            conn.close()
