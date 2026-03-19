from flask import request, jsonify
from services.service_service import ServiceService


class ServiceController:
    def __init__(self):
        self.service_service = ServiceService()
    
    def create_service(self):
        """Tạo service mới"""
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data or 'service_name' not in data or not data['service_name']:
                return jsonify({
                    'success': False,
                    'message': 'Tên dịch vụ là bắt buộc'
                }), 400
            
            # Validate service_name length
            if len(data['service_name'].strip()) < 2:
                return jsonify({
                    'success': False,
                    'message': 'Tên dịch vụ phải có ít nhất 2 ký tự'
                }), 400
            
            result = self.service_service.create_service(data)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Dịch vụ đã được tạo thành công'
            }), 201
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_service(self, service_id):
        """Lấy thông tin service theo ID"""
        try:
            service = self.service_service.get_service_by_id(service_id)
            
            if not service:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy dịch vụ'
                }), 404
            
            return jsonify({
                'success': True,
                'data': service
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_all_services(self):
        """Lấy danh sách tất cả services"""
        try:
            services = self.service_service.get_all_services()
            
            return jsonify({
                'success': True,
                'data': services,
                'count': len(services)
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def update_service(self, service_id):
        """Cập nhật service"""
        try:
            data = request.get_json()
            
            # Validate service exists
            existing_service = self.service_service.get_service_by_id(service_id)
            if not existing_service:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy dịch vụ'
                }), 404
            
            # Validate service_name if provided
            if 'service_name' in data and data['service_name']:
                if len(data['service_name'].strip()) < 2:
                    return jsonify({
                        'success': False,
                        'message': 'Tên dịch vụ phải có ít nhất 2 ký tự'
                    }), 400
            
            result = self.service_service.update_service(service_id, data)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Dịch vụ đã được cập nhật thành công'
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def delete_service(self, service_id):
        """Xóa service"""
        try:
            # Validate service exists
            existing_service = self.service_service.get_service_by_id(service_id)
            if not existing_service:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy dịch vụ'
                }), 404
            
            result = self.service_service.delete_service(service_id)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Dịch vụ đã được xóa thành công'
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def search_services(self):
        """Tìm kiếm services theo tên"""
        try:
            keyword = request.args.get('keyword', '').strip()
            
            if not keyword:
                return jsonify({
                    'success': False,
                    'message': 'Từ khóa tìm kiếm là bắt buộc'
                }), 400
            
            if len(keyword) < 2:
                return jsonify({
                    'success': False,
                    'message': 'Từ khóa tìm kiếm phải có ít nhất 2 ký tự'
                }), 400
            
            services = self.service_service.search_services(keyword)
            
            return jsonify({
                'success': True,
                'data': services,
                'count': len(services),
                'keyword': keyword
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
