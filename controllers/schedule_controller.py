from flask import request, jsonify
from services.schedule_service import ScheduleService


class ScheduleController:
    def __init__(self):
        self.schedule_service = ScheduleService()
    
    def create_appointment(self):
        """Tạo lịch hẹn mới"""
        try:
            # Xử lý cả JSON và form data
            if request.content_type and 'application/json' in request.content_type:
                data = request.get_json()
            else:
                data = request.form.to_dict()
            
            # Xử lý ngày hẹn - nếu chỉ có ngày, thêm giờ mặc định 09:00:00
            if 'appointmentDate' in data:
                data['appointment_date'] = data['appointmentDate']
            
            # Chuyển đổi tên field từ form sang database field
            field_mapping = {
                'fullName': 'customer_name',
                'phone': 'customer_phone',
                'workUnit': 'work_unit_id',
                'officerName': 'officer_name',
                'appointmentTime': 'appointment_time',
                'notes': 'other_info'
            }
            
            # Chuyển đổi field names
            processed_data = {}
            for form_field, db_field in field_mapping.items():
                if form_field in data:
                    processed_data[db_field] = data[form_field]
            
            # Giữ nguyên các field đã đúng tên
            for field in ['appointment_date', 'customer_name', 'customer_phone', 'work_unit_id', 'officer_name', 'appointment_time', 'other_info']:
                if field in data:
                    processed_data[field] = data[field]
            
            # Validate required fields
            required_fields = ['appointment_date', 'customer_name', 'work_unit_id']
            for field in required_fields:
                if field not in processed_data or not processed_data[field]:
                    return jsonify({
                        'success': False,
                        'message': f'Trường {field} là bắt buộc'
                    }), 400
            
            # Validate appointment_date format
            try:
                from datetime import datetime
                datetime.strptime(processed_data['appointment_date'], '%Y-%m-%d')
            except ValueError:
                return jsonify({
                    'success': False,
                    'message': 'Định dạng ngày không đúng. Sử dụng: YYYY-MM-DD'
                }), 400
            
            result = self.schedule_service.create_appointment(processed_data)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Lịch hẹn đã được tạo thành công'
            }), 201
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_appointment(self, appointment_id):
        """Lấy thông tin lịch hẹn theo ID"""
        try:
            appointment = self.schedule_service.get_appointment_by_id(appointment_id)
            
            if not appointment:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy lịch hẹn'
                }), 404
            
            return jsonify({
                'success': True,
                'data': appointment
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_all_appointments(self):
        """Lấy danh sách tất cả lịch hẹn"""
        try:
            appointments = self.schedule_service.get_all_appointments()
            
            return jsonify({
                'success': True,
                'data': appointments,
                'count': len(appointments)
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def update_appointment(self, appointment_id):
        """Cập nhật lịch hẹn"""
        try:
            data = request.get_json()
            
            # Validate appointment exists
            existing_appointment = self.schedule_service.get_appointment_by_id(appointment_id)
            if not existing_appointment:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy lịch hẹn'
                }), 404
            
            # Validate appointment_date format if provided
            if 'appointment_date' in data and data['appointment_date']:
                try:
                    from datetime import datetime
                    datetime.strptime(data['appointment_date'], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return jsonify({
                        'success': False,
                        'message': 'Định dạng ngày không đúng. Sử dụng: YYYY-MM-DD HH:MM:SS'
                    }), 400
            
            result = self.schedule_service.update_appointment(appointment_id, data)
            
            return jsonify({
                'success': True,
                'data': result
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def delete_appointment(self, appointment_id):
        """Xóa lịch hẹn"""
        try:
            # Validate appointment exists
            existing_appointment = self.schedule_service.get_appointment_by_id(appointment_id)
            if not existing_appointment:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy lịch hẹn'
                }), 404
            
            result = self.schedule_service.delete_appointment(appointment_id)
            
            return jsonify({
                'success': True,
                'data': result
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_appointments_by_date(self):
        """Lấy lịch hẹn theo ngày"""
        try:
            date = request.args.get('date')
            
            if not date:
                return jsonify({
                    'success': False,
                    'message': 'Tham số date là bắt buộc'
                }), 400
            
            # Validate date format
            try:
                from datetime import datetime
                datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                return jsonify({
                    'success': False,
                    'message': 'Định dạng ngày không đúng. Sử dụng: YYYY-MM-DD'
                }), 400
            
            appointments = self.schedule_service.get_appointments_by_date(date)
            
            return jsonify({
                'success': True,
                'data': appointments,
                'count': len(appointments)
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500