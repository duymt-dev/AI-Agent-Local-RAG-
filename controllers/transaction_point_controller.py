from flask import request, jsonify
from services.transaction_point_service import TransactionPointService


class TransactionPointController:
    def __init__(self):
        self.transaction_point_service = TransactionPointService()
    
    def create_transaction_point(self):
        """Tạo transaction point mới"""
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data or 'point_name' not in data or not data['point_name']:
                return jsonify({
                    'success': False,
                    'message': 'Tên điểm giao dịch là bắt buộc'
                }), 400
            
            # Validate point_name length
            if len(data['point_name'].strip()) < 2:
                return jsonify({
                    'success': False,
                    'message': 'Tên điểm giao dịch phải có ít nhất 2 ký tự'
                }), 400
            
            result = self.transaction_point_service.create_transaction_point(data)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Điểm giao dịch đã được tạo thành công'
            }), 201
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_transaction_point(self, transaction_point_id):
        """Lấy thông tin transaction point theo ID"""
        try:
            transaction_point = self.transaction_point_service.get_transaction_point_by_id(transaction_point_id)
            
            if not transaction_point:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy điểm giao dịch'
                }), 404
            
            return jsonify({
                'success': True,
                'data': transaction_point
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def get_all_transaction_points(self):
        """Lấy danh sách tất cả transaction points"""
        try:
            transaction_points = self.transaction_point_service.get_all_transaction_points()
            
            return jsonify({
                'success': True,
                'data': transaction_points,
                'count': len(transaction_points)
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def update_transaction_point(self, transaction_point_id):
        """Cập nhật transaction point"""
        try:
            data = request.get_json()
            
            # Validate transaction point exists
            existing_transaction_point = self.transaction_point_service.get_transaction_point_by_id(transaction_point_id)
            if not existing_transaction_point:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy điểm giao dịch'
                }), 404
            
            # Validate point_name if provided
            if 'point_name' in data and data['point_name']:
                if len(data['point_name'].strip()) < 2:
                    return jsonify({
                        'success': False,
                        'message': 'Tên điểm giao dịch phải có ít nhất 2 ký tự'
                    }), 400
            
            result = self.transaction_point_service.update_transaction_point(transaction_point_id, data)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Điểm giao dịch đã được cập nhật thành công'
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def delete_transaction_point(self, transaction_point_id):
        """Xóa transaction point"""
        try:
            # Validate transaction point exists
            existing_transaction_point = self.transaction_point_service.get_transaction_point_by_id(transaction_point_id)
            if not existing_transaction_point:
                return jsonify({
                    'success': False,
                    'message': 'Không tìm thấy điểm giao dịch'
                }), 404
            
            result = self.transaction_point_service.delete_transaction_point(transaction_point_id)
            
            return jsonify({
                'success': True,
                'data': result,
                'message': 'Điểm giao dịch đã được xóa thành công'
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
    
    def search_transaction_points(self):
        """Tìm kiếm transaction points theo tên"""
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
            
            transaction_points = self.transaction_point_service.search_transaction_points(keyword)
            
            return jsonify({
                'success': True,
                'data': transaction_points,
                'count': len(transaction_points),
                'keyword': keyword
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 500
