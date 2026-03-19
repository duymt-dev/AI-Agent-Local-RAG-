from flask import request, jsonify, render_template
from services.evaluation_service import EvaluationService
from utils.debug_logger import log, log_function_call, log_function_result, log_api_call

class EvaluationController:
    def __init__(self):
        log_function_call("EvaluationController.__init__")
        self.evaluation_service = EvaluationService()
        log("EvaluationController initialized with EvaluationService")
        log_function_result("EvaluationController.__init__", "EvaluationController instance created")
    
    def find_schedules(self):
        """Tìm lịch hẹn theo tên và số điện thoại"""
        log_function_call("EvaluationController.find_schedules")
        try:
            data = request.get_json() if request.is_json else request.form
            log(f"Received search data: {data}")
            
            # Validate required fields
            required_fields = ['customer_name', 'customer_phone']
            for field in required_fields:
                if field not in data or not data[field]:
                    log(f"Missing required field: {field}", 'ERROR')
                    error_response = {
                        'success': False,
                        'message': f'Trường {field} là bắt buộc'
                    }
                    log_function_result("EvaluationController.find_schedules", error=error_response)
                    return jsonify(error_response), 400
            
            log(f"Searching for customer: {data['customer_name']}, phone: {data['customer_phone']}")
            
            # Thử tìm kiếm chính xác trước
            result = self.evaluation_service.find_schedules_by_customer(
                data['customer_name'], 
                data['customer_phone']
            )
            log(f"Exact search result: {result}")
            
            # Nếu không tìm thấy, thử tìm kiếm mờ
            if result['success'] and len(result['schedules']) == 0:
                log("No exact matches found, trying fuzzy search")
                fuzzy_result = self.evaluation_service.find_schedules_fuzzy(
                    data['customer_name'], 
                    data['customer_phone']
                )
                if fuzzy_result['success'] and len(fuzzy_result['schedules']) > 0:
                    fuzzy_result['message'] = 'Tìm thấy kết quả gần giống'
                    fuzzy_result['is_fuzzy'] = True
                    log(f"Fuzzy search found {len(fuzzy_result['schedules'])} results")
                    log_function_result("EvaluationController.find_schedules", fuzzy_result)
                    return jsonify(fuzzy_result), 200
            
            if result['success']:
                result['is_fuzzy'] = False
                log(f"Exact search found {len(result['schedules'])} results")
                log_function_result("EvaluationController.find_schedules", result)
                return jsonify(result), 200
            else:
                log(f"Search failed: {result['message']}", 'ERROR')
                log_function_result("EvaluationController.find_schedules", error=result)
                return jsonify(result), 400
                
        except Exception as e:
            log(f"Find schedules error: {str(e)}", 'ERROR')
            error_response = {
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }
            log_function_result("EvaluationController.find_schedules", error=error_response)
            return jsonify(error_response), 500
    
    def get_schedule_details(self, schedule_id):
        """Lấy chi tiết lịch hẹn"""
        log_function_call("EvaluationController.get_schedule_details", args=[schedule_id])
        try:
            log(f"Getting schedule details for ID: {schedule_id}")
            result = self.evaluation_service.get_schedule_details(schedule_id)
            log(f"Schedule details result: {result}")
            
            if result['success']:
                log_function_result("EvaluationController.get_schedule_details", result)
                return jsonify(result), 200
            else:
                log(f"Schedule not found: {result['message']}", 'ERROR')
                log_function_result("EvaluationController.get_schedule_details", error=result)
                return jsonify(result), 404
                
        except Exception as e:
            log(f"Get schedule details error: {str(e)}", 'ERROR')
            error_response = {
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }
            log_function_result("EvaluationController.get_schedule_details", error=error_response)
            return jsonify(error_response), 500
    
    def create_evaluation(self):
        """Tạo đánh giá mới"""
        log_function_call("EvaluationController.create_evaluation")
        try:
            data = request.get_json() if request.is_json else request.form
            log(f"Received evaluation data: {data}")
            
            required_fields = [
                'customer_name',
                'phone',
                'rating_ai_features',
                'rating_ai_answer',
                'rating_ai_response_time'
            ]
            for field in required_fields:
                if field not in data or not data[field]:
                    log(f"Missing required field: {field}", 'ERROR')
                    error_response = {
                        'success': False,
                        'message': f'Field {field} is required'
                    }
                    log_function_result("EvaluationController.create_evaluation", error=error_response)
                    return jsonify(error_response), 400
            
            rating_fields = [
                'rating_ai_features',
                'rating_ai_answer',
                'rating_ai_response_time'
            ]
            evaluation_data = {
                'customer_name': data.get('customer_name', ''),
                'phone': data.get('phone', ''),
                'feedback': data.get('feedback', ''),
                'comment': data.get('comment', '')
            }
            try:
                for field in rating_fields:
                    evaluation_data[field] = int(data.get(field, 0))
            except (TypeError, ValueError):
                log("Invalid numeric values in evaluation data", 'ERROR')
                error_response = {
                    'success': False,
                    'message': 'Các trường đánh giá phải là số'
                }
                log_function_result("EvaluationController.create_evaluation", error=error_response)
                return jsonify(error_response), 400
            
            log(f"Processed evaluation data: {evaluation_data}")
            
            log("Creating evaluation in service")
            result = self.evaluation_service.create_evaluation(evaluation_data)
            log(f"Evaluation creation result: {result}")
            
            if result['success']:
                log_function_result("EvaluationController.create_evaluation", result)
                return jsonify(result), 201
            
            log(f"Evaluation creation failed: {result['message']}", 'ERROR')
            log_function_result("EvaluationController.create_evaluation", error=result)
            return jsonify(result), 400
                
        except Exception as e:
            log(f"Create evaluation error: {str(e)}", 'ERROR')
            error_response = {
                'success': False,
                'message': f'Server error: {str(e)}'
            }
            log_function_result("EvaluationController.create_evaluation", error=error_response)
            return jsonify(error_response), 500
    
    def get_all_evaluations(self):
        """Lấy tất cả đánh giá"""
        try:
            result = self.evaluation_service.get_all_evaluations()
            
            if result['success']:
                return jsonify(result), 200
            else:
                return jsonify(result), 500
                
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }), 500
    
    def get_evaluation_statistics(self):
        """Lấy thống kê đánh giá"""
        try:
            result = self.evaluation_service.get_evaluation_statistics()
            
            if result['success']:
                return jsonify(result), 200
            else:
                return jsonify(result), 500
                
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }), 500
    
    def update_evaluation(self, evaluation_id):
        """Cập nhật đánh giá"""
        try:
            data = request.get_json() if request.is_json else request.form
            
            rating_fields = [
                'rating_ai_features',
                'rating_ai_answer',
                'rating_ai_response_time'
            ]
            for field in rating_fields:
                if field in data and data[field] not in (None, ''):
                    try:
                        data[field] = int(data[field])
                    except ValueError:
                        return jsonify({
                            'success': False,
                            'message': f'{field} phải là số'
                        }), 400
            
            result = self.evaluation_service.update_evaluation(evaluation_id, data)
            
            if result['success']:
                return jsonify(result), 200
            else:
                return jsonify(result), 400
                
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }), 500
    
    def delete_evaluation(self, evaluation_id):
        """Xóa đánh giá"""
        try:
            result = self.evaluation_service.delete_evaluation(evaluation_id)
            
            if result['success']:
                return jsonify(result), 200
            else:
                return jsonify(result), 404
                
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Lỗi server: {str(e)}'
            }), 500
    
    # Template rendering methods
    def evaluation_search_page(self):
        """Trang tìm kiếm lịch hẹn để đánh giá"""
        return render_template('evaluation_search.html')
    
    def evaluation_form_page(self, schedule_id):
        """Trang form đánh giá"""
        result = self.evaluation_service.get_schedule_details(schedule_id)
        
        if result['success']:
            return render_template('evaluation_form.html', 
                                 schedule=result['schedule'])
        else:
            return render_template('error.html', 
                                 message=result['message']), 404
    
    def evaluation_list_page(self):
        """Trang danh sách đánh giá (admin)"""
        result = self.evaluation_service.get_all_evaluations()
        stats_result = self.evaluation_service.get_evaluation_statistics()
        
        evaluations = result['evaluations'] if result['success'] else []
        statistics = stats_result['statistics'] if stats_result['success'] else {}
        
        return render_template('evaluation_list.html', 
                             evaluations=evaluations,
                             statistics=statistics)
    
    def evaluation_success_page(self):
        """Trang thành công sau khi gửi đánh giá"""
        return render_template('evaluation_success.html')
