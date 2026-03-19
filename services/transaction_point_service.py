import sqlite3
from datetime import datetime
from models.transaction_point import TransactionPoint
from utils.datetime_helper import get_vietnam_now_str


class TransactionPointService:
    def __init__(self):
        self.db_path = "database/coopbank.db"
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_transaction_point(self, transaction_point_data):
        """
        Tạo transaction point mới
        transaction_point_data: {
            'point_name': 'Tên điểm giao dịch',
            'point_address': 'Địa chỉ',
            'point_phone': 'Số điện thoại'
        }
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            transaction_point = TransactionPoint(
                point_name=transaction_point_data['point_name'],
                point_address=transaction_point_data.get('point_address'),
                point_phone=transaction_point_data.get('point_phone')
            )
            
            cursor.execute('''
                INSERT INTO tbl_transaction_points (point_name, point_address, point_phone, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                transaction_point.point_name,
                transaction_point.point_address,
                transaction_point.point_phone,
                get_vietnam_now_str(),
                get_vietnam_now_str()
            ))
            
            transaction_point_id = cursor.lastrowid
            conn.commit()
            
            return {
                'id': transaction_point_id,
                'point_name': transaction_point.point_name,
                'point_address': transaction_point.point_address,
                'point_phone': transaction_point.point_phone,
                'message': 'Điểm giao dịch đã được tạo thành công'
            }
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi tạo điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
    
    def get_transaction_point_by_id(self, transaction_point_id):
        """Lấy thông tin transaction point theo ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tbl_transaction_points WHERE id = ?', (transaction_point_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'id': row['id'],
                    'point_name': row['point_name'],
                    'point_address': row['point_address'],
                    'point_phone': row['point_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                }
            return None
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy thông tin điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
    
    def get_all_transaction_points(self):
        """Lấy danh sách tất cả transaction points"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tbl_transaction_points ORDER BY point_name ASC')
            rows = cursor.fetchall()
            transaction_points = []
            
            for row in rows:
                transaction_points.append({
                    'id': row['id'],
                    'point_name': row['point_name'],
                    'point_address': row['point_address'],
                    'point_phone': row['point_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return transaction_points
            
        except Exception as e:
            raise Exception(f"Lỗi khi lấy danh sách điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
    
    def update_transaction_point(self, transaction_point_id, transaction_point_data):
        """Cập nhật transaction point"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE tbl_transaction_points 
                SET point_name=?, point_address=?, point_phone=?, updated_at=?
                WHERE id=?
            ''', (
                transaction_point_data.get('point_name'),
                transaction_point_data.get('point_address'),
                transaction_point_data.get('point_phone'),
                get_vietnam_now_str(),
                transaction_point_id
            ))
            
            if cursor.rowcount == 0:
                raise Exception("Không tìm thấy điểm giao dịch để cập nhật")
            
            conn.commit()
            return {'message': 'Điểm giao dịch đã được cập nhật thành công'}
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi cập nhật điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
    
    def delete_transaction_point(self, transaction_point_id):
        """Xóa transaction point"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Kiểm tra xem transaction point có đang được sử dụng không
            cursor.execute('SELECT COUNT(*) as count FROM tbl_schedules WHERE transaction_point_id = ?', (transaction_point_id,))
            result = cursor.fetchone()
            
            if result['count'] > 0:
                raise Exception("Không thể xóa điểm giao dịch này vì đang có lịch hẹn sử dụng")
            
            cursor.execute('DELETE FROM tbl_transaction_points WHERE id = ?', (transaction_point_id,))
            
            if cursor.rowcount == 0:
                raise Exception("Không tìm thấy điểm giao dịch để xóa")
            
            conn.commit()
            return {'message': 'Điểm giao dịch đã được xóa thành công'}
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Lỗi khi xóa điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
    
    def search_transaction_points(self, keyword):
        """Tìm kiếm transaction points theo tên"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM tbl_transaction_points 
                WHERE point_name LIKE ? 
                ORDER BY point_name ASC
            ''', (f'%{keyword}%',))
            
            rows = cursor.fetchall()
            transaction_points = []
            
            for row in rows:
                transaction_points.append({
                    'id': row['id'],
                    'point_name': row['point_name'],
                    'point_address': row['point_address'],
                    'point_phone': row['point_phone'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            return transaction_points
            
        except Exception as e:
            raise Exception(f"Lỗi khi tìm kiếm điểm giao dịch: {str(e)}")
        
        finally:
            conn.close()
