from flask import Blueprint, request
from controllers.evaluation_controller import EvaluationController
from utils.debug_logger import log, log_api_call

# Tạo blueprint cho evaluation routes
evaluation_bp = Blueprint('evaluation', __name__)

evaluation_controller = EvaluationController()

# API Routes
@evaluation_bp.route("/api/evaluation/find-schedules", methods=["POST"])
def find_schedules():
    """Tìm lịch hẹn theo tên và số điện thoại"""
    log_api_call("POST", "/api/evaluation/find-schedules", request.get_json())
    log("Evaluation route: /api/evaluation/find-schedules - Finding schedules")
    return evaluation_controller.find_schedules()

@evaluation_bp.route("/api/evaluation/schedule/<int:schedule_id>", methods=["GET"])
def get_schedule_details(schedule_id):
    """Lấy chi tiết lịch hẹn"""
    log_api_call("GET", f"/api/evaluation/schedule/{schedule_id}")
    log(f"Evaluation route: /api/evaluation/schedule/{schedule_id} - Getting schedule details")
    return evaluation_controller.get_schedule_details(schedule_id)

@evaluation_bp.route("/api/evaluation", methods=["POST"])
def create_evaluation():
    """Tạo đánh giá mới"""
    log_api_call("POST", "/api/evaluation", request.get_json())
    log("Evaluation route: /api/evaluation - Creating evaluation")
    return evaluation_controller.create_evaluation()

@evaluation_bp.route("/api/evaluation", methods=["GET"])
def get_all_evaluations():
    """Lấy tất cả đánh giá"""
    return evaluation_controller.get_all_evaluations()

@evaluation_bp.route("/api/evaluation/statistics", methods=["GET"])
def get_evaluation_statistics():
    """Lấy thống kê đánh giá"""
    return evaluation_controller.get_evaluation_statistics()

@evaluation_bp.route("/api/evaluation/<int:evaluation_id>", methods=["PUT"])
def update_evaluation(evaluation_id):
    """Cập nhật đánh giá"""
    return evaluation_controller.update_evaluation(evaluation_id)

@evaluation_bp.route("/api/evaluation/<int:evaluation_id>", methods=["DELETE"])
def delete_evaluation(evaluation_id):
    """Xóa đánh giá"""
    return evaluation_controller.delete_evaluation(evaluation_id)

# Web Routes (Template rendering)
@evaluation_bp.route("/evaluation", methods=["GET"])
def evaluation_search_page():
    """Trang tìm kiếm lịch hẹn để đánh giá"""
    return evaluation_controller.evaluation_search_page()

@evaluation_bp.route("/evaluation/form/<int:schedule_id>", methods=["GET"])
def evaluation_form_page(schedule_id):
    """Trang form đánh giá"""
    return evaluation_controller.evaluation_form_page(schedule_id)

@evaluation_bp.route("/evaluation/success", methods=["GET"])
def evaluation_success_page():
    """Trang thành công sau khi gửi đánh giá"""
    return evaluation_controller.evaluation_success_page()

@evaluation_bp.route("/admin/evaluation", methods=["GET"])
def evaluation_list_page():
    """Trang danh sách đánh giá (admin)"""
    return evaluation_controller.evaluation_list_page()
