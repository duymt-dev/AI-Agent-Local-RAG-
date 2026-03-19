import sqlite3
from datetime import datetime
from models.evaluation import Evaluation
from models.schedule import Schedule
from models.customer import Customer
from utils.debug_logger import log, log_function_call, log_function_result, log_database_operation

class EvaluationService:
    def __init__(self):
        log_function_call("EvaluationService.__init__")
        self.db_path = "database/coopbank.db"
        log(f"EvaluationService initialized with database: {self.db_path}")
        log_function_result("EvaluationService.__init__", "EvaluationService instance created")
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def create_evaluation(self, evaluation_data):
        """
        Tạo đánh giá mới
        evaluation_data: {
            'customer_name': str,
            'phone': str,
            'rating_ai_features': int (1-5),
            'rating_ai_answer': int (1-5),
            'rating_ai_response_time': int (1-5),
            'comment': str (optional)
        }
        """
        log_function_call("EvaluationService.create_evaluation", args=[evaluation_data])
        log(f"Creating evaluation for customer: {evaluation_data.get('customer_name')}")
        
        try:
            # Validate ratings
            rating_fields = [
                ('rating_ai_features', 'AI feature rating'),
                ('rating_ai_answer', 'AI answer rating'),
                ('rating_ai_response_time', 'AI response time rating'),
            ]
            for field, label in rating_fields:
                if field not in evaluation_data:
                    return {
                        'success': False,
                        'message': f'{label} must be between 1 and 5 stars'
                    }
                try:
                    value = int(evaluation_data[field])
                except (TypeError, ValueError):
                    return {
                        'success': False,
                        'message': f'{label} must be a number between 1 and 5'
                    }
                if not (1 <= value <= 5):
                    return {
                        'success': False,
                        'message': f'{label} must be between 1 and 5 stars'
                    }
                evaluation_data[field] = value
            
            # Tạo evaluation mới
            evaluation = Evaluation(
                customer_name=evaluation_data['customer_name'],
                phone=evaluation_data['phone'],
                rating_ai_features=evaluation_data['rating_ai_features'],
                rating_ai_answer=evaluation_data['rating_ai_answer'],
                rating_ai_response_time=evaluation_data['rating_ai_response_time'],
                comment=evaluation_data.get('feedback', evaluation_data.get('comment', ''))
            )
            
            evaluation.save()
            
            return {
                'success': True,
                'message': 'Evaluation submitted successfully',
                'evaluation_id': evaluation.id
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Error creating evaluation: {str(e)}'
            }
    
    def find_schedules_by_customer(self, customer_name, phone):
        """
        Tìm lịch hẹn theo tên và số điện thoại khách hàng
        Hỗ trợ tìm kiếm linh hoạt (không phân biệt hoa thường, loại bỏ khoảng trắng thừa)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Chuẩn hóa input
            normalized_name = customer_name.strip().lower()
            normalized_phone = phone.replace(' ', '').replace('-', '').replace('+84', '0')
            
            cursor.execute('''
                SELECT 
                    s.id, s.appointment_date, s.other_info,
                    wu.unit_name,
                    c.customer_name, c.customer_phone,
                    CASE 
                        WHEN EXISTS (
                            SELECT 1 FROM tbl_evaluation e 
                            WHERE LOWER(TRIM(e.customer_name)) = LOWER(TRIM(c.customer_name))
                              AND REPLACE(REPLACE(REPLACE(e.phone, ' ', ''), '-', ''), '+84', '0') = REPLACE(REPLACE(REPLACE(c.customer_phone, ' ', ''), '-', ''), '+84', '0')
                        ) THEN 1 
                        ELSE 0 
                    END as has_evaluation
                FROM tbl_schedules s
                JOIN tbl_customer c ON c.schedule_id = s.id
                JOIN tbl_work_units wu ON s.work_unit_id = wu.id
                WHERE LOWER(TRIM(c.customer_name)) = ? 
                  AND REPLACE(REPLACE(REPLACE(c.customer_phone, ' ', ''), '-', ''), '+84', '0') = ?
                ORDER BY s.appointment_date DESC
            ''', (normalized_name, normalized_phone))
            
            schedules = []
            for row in cursor.fetchall():
                schedules.append({
                    'id': row['id'],
                    'appointment_date': row['appointment_date'],
                    'other_info': row['other_info'],
                    'unit_name': row['unit_name'],
                    'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone'],
                    'has_evaluation': bool(row['has_evaluation'])
                })
            
            conn.close()
            
            return {
                'success': True,
                'schedules': schedules
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi tìm lịch hẹn: {str(e)}'
            }
    
    def find_schedules_fuzzy(self, customer_name, phone):
        """
        Tìm kiếm mờ (fuzzy search) - tìm các kết quả gần giống
        Sử dụng khi tìm kiếm chính xác không có kết quả
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Tách từ trong tên để tìm kiếm từng phần
            name_parts = customer_name.strip().lower().split()
            
            # Tạo điều kiện LIKE cho từng phần tên
            name_conditions = []
            name_params = []
            for part in name_parts:
                name_conditions.append("LOWER(c.customer_name) LIKE ?")
                name_params.append(f"%{part}%")
            
            # Chuẩn hóa số điện thoại
            normalized_phone = phone.replace(' ', '').replace('-', '').replace('+84', '0')
            
            # Query với điều kiện LIKE
            where_clause = f"({' AND '.join(name_conditions)}) AND REPLACE(REPLACE(REPLACE(c.customer_phone, ' ', ''), '-', ''), '+84', '0') LIKE ?"
            name_params.append(f"%{normalized_phone}%")
            
            cursor.execute(f'''
                SELECT 
                    s.id, s.appointment_date, s.other_info,
                    wu.unit_name,
                    c.customer_name, c.customer_phone,
                    CASE 
                        WHEN EXISTS (
                            SELECT 1 FROM tbl_evaluation e 
                            WHERE LOWER(TRIM(e.customer_name)) = LOWER(TRIM(c.customer_name))
                              AND REPLACE(REPLACE(REPLACE(e.phone, ' ', ''), '-', ''), '+84', '0') = REPLACE(REPLACE(REPLACE(c.customer_phone, ' ', ''), '-', ''), '+84', '0')
                        ) THEN 1 
                        ELSE 0 
                    END as has_evaluation
                FROM tbl_schedules s
                JOIN tbl_customer c ON c.schedule_id = s.id
                JOIN tbl_work_units wu ON s.work_unit_id = wu.id
                WHERE {where_clause}
                ORDER BY s.appointment_date DESC
            ''', name_params)
            
            schedules = []
            for row in cursor.fetchall():
                schedules.append({
                    'id': row['id'],
                    'appointment_date': row['appointment_date'],
                    'other_info': row['other_info'],
                    'unit_name': row['unit_name'],
                    'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone'],
                    'has_evaluation': bool(row['has_evaluation'])
                })
            
            conn.close()
            
            return {
                'success': True,
                'schedules': schedules
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi tìm lịch hẹn fuzzy: {str(e)}'
            }
    
    def get_schedule_details(self, schedule_id):
        """
        Lấy chi tiết lịch hẹn để hiển thị trong form đánh giá
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    s.id, s.appointment_date, s.other_info,
                    wu.unit_name,
                    c.customer_name, c.customer_phone
                FROM tbl_schedules s
                JOIN tbl_customer c ON c.schedule_id = s.id
                JOIN tbl_work_units wu ON s.work_unit_id = wu.id
                WHERE s.id = ?
            ''', (schedule_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'success': True,
                    'schedule': {
                        'id': row['id'],
                        'appointment_date': row['appointment_date'],
                        'other_info': row['other_info'],
                        'unit_name': row['unit_name'],
                        'customer_name': row['customer_name'],
                    'customer_phone': row['customer_phone']
                    }
                }
            else:
                return {
                    'success': False,
                    'message': 'Không tìm thấy lịch hẹn'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi lấy thông tin lịch hẹn: {str(e)}'
            }
    
    def get_all_evaluations(self):
        """
        Lấy tất cả đánh giá với thông tin chi tiết
        """
        try:
            evaluations = Evaluation.get_all()
            
            result = []
            for evaluation in evaluations:
                result.append({
                    'id': evaluation.id,
                    'customer_name': evaluation.customer_name,
                    'phone': evaluation.phone,
                    'rating_ai_features': evaluation.rating_ai_features,
                    'rating_ai_answer': evaluation.rating_ai_answer,
                    'rating_ai_response_time': evaluation.rating_ai_response_time,
                    'comment': evaluation.comment,
                    'created_at': evaluation.created_at,
                    'updated_at': evaluation.updated_at
                })
            
            return {
                'success': True,
                'evaluations': result
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi lấy danh sách đánh giá: {str(e)}'
            }
    
    def get_evaluation_statistics(self):
        """
        Lấy thống kê đánh giá
        """
        try:
            # Thống kê tổng quan
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Tổng số đánh giá
            cursor.execute('SELECT COUNT(*) as total FROM tbl_evaluation')
            total_evaluations = cursor.fetchone()['total']
            
            # Điểm trung bình cho từng tiêu chí
            cursor.execute('''
                SELECT 
                    AVG(rating_ai_features) AS avg_features,
                    AVG(rating_ai_answer) AS avg_answer,
                    AVG(rating_ai_response_time) AS avg_response_time
                FROM tbl_evaluation 
            ''')
            averages = cursor.fetchone()
            
            def get_distribution(column):
                cursor.execute(f'''
                    SELECT {column} AS rating, COUNT(*) as count
                    FROM tbl_evaluation
                    WHERE {column} IS NOT NULL
                    GROUP BY {column}
                ORDER BY rating DESC
            ''')
                return [dict(row) for row in cursor.fetchall()]
            
            distributions = {
                'rating_ai_features': get_distribution('rating_ai_features'),
                'rating_ai_answer': get_distribution('rating_ai_answer'),
                'rating_ai_response_time': get_distribution('rating_ai_response_time')
            }
            
            conn.close()
            
            return {
                'success': True,
                'statistics': {
                    'total_evaluations': total_evaluations,
                    'averages': {
                        'rating_ai_features': round(averages['avg_features'], 2) if averages['avg_features'] else 0,
                        'rating_ai_answer': round(averages['avg_answer'], 2) if averages['avg_answer'] else 0,
                        'rating_ai_response_time': round(averages['avg_response_time'], 2) if averages['avg_response_time'] else 0,
                    },
                    'distributions': distributions
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi lấy thống kê: {str(e)}'
            }
    
    def update_evaluation(self, evaluation_id, evaluation_data):
        """
        Cập nhật đánh giá
        """
        try:
            evaluation = Evaluation.find_by_id(evaluation_id)
            if not evaluation:
                return {
                    'success': False,
                    'message': 'Không tìm thấy đánh giá'
                }
            
            rating_fields = [
                'rating_ai_features',
                'rating_ai_answer',
                'rating_ai_response_time'
            ]
            for field in rating_fields:
                if field in evaluation_data and evaluation_data[field] not in (None, ''):
                    try:
                        value = int(evaluation_data[field])
                    except (TypeError, ValueError):
                        return {
                            'success': False,
                            'message': f'{field} phải là số'
                        }
                    if not (1 <= value <= 5):
                        return {
                            'success': False,
                            'message': f'{field} phải từ 1 đến 5 sao'
                        }
                    setattr(evaluation, field, value)
            
            # Cập nhật các field
            if 'customer_name' in evaluation_data:
                evaluation.customer_name = evaluation_data['customer_name']
            if 'phone' in evaluation_data:
                evaluation.phone = evaluation_data['phone']
            if 'comment' in evaluation_data:
                evaluation.comment = evaluation_data['comment']
            
            evaluation.save()
            
            return {
                'success': True,
                'message': 'Đánh giá đã được cập nhật'
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi cập nhật đánh giá: {str(e)}'
            }
    
    def delete_evaluation(self, evaluation_id):
        """
        Xóa đánh giá
        """
        try:
            evaluation = Evaluation.find_by_id(evaluation_id)
            if not evaluation:
                return {
                    'success': False,
                    'message': 'Không tìm thấy đánh giá'
                }
            
            evaluation.delete()
            
            return {
                'success': True,
                'message': 'Đánh giá đã được xóa'
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Lỗi khi xóa đánh giá: {str(e)}'
            }
