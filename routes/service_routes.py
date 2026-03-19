from flask import Blueprint
from controllers.service_controller import ServiceController

# Tạo blueprint cho service routes
service_bp = Blueprint('service', __name__)

service_controller = ServiceController()

@service_bp.route("/api/services", methods=["POST"])
def create_service():
    """Tạo service mới"""
    return service_controller.create_service()

@service_bp.route("/api/services/<int:service_id>", methods=["GET"])
def get_service(service_id):
    """Lấy thông tin service theo ID"""
    return service_controller.get_service(service_id)

@service_bp.route("/api/services", methods=["GET"])
def get_all_services():
    """Lấy danh sách tất cả services"""
    return service_controller.get_all_services()

@service_bp.route("/api/services/<int:service_id>", methods=["PUT"])
def update_service(service_id):
    """Cập nhật service"""
    return service_controller.update_service(service_id)

@service_bp.route("/api/services/<int:service_id>", methods=["DELETE"])
def delete_service(service_id):
    """Xóa service"""
    return service_controller.delete_service(service_id)

@service_bp.route("/api/services/search", methods=["GET"])
def search_services():
    """Tìm kiếm services theo tên"""
    return service_controller.search_services()
