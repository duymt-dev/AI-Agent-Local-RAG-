from flask import Blueprint
from controllers.transaction_point_controller import TransactionPointController

# Tạo blueprint cho transaction point routes
transaction_point_bp = Blueprint('transaction_point', __name__)

transaction_point_controller = TransactionPointController()

@transaction_point_bp.route("/api/transaction-points", methods=["POST"])
def create_transaction_point():
    """Tạo transaction point mới"""
    return transaction_point_controller.create_transaction_point()

@transaction_point_bp.route("/api/transaction-points/<int:transaction_point_id>", methods=["GET"])
def get_transaction_point(transaction_point_id):
    """Lấy thông tin transaction point theo ID"""
    return transaction_point_controller.get_transaction_point(transaction_point_id)

@transaction_point_bp.route("/api/transaction-points", methods=["GET"])
def get_all_transaction_points():
    """Lấy danh sách tất cả transaction points"""
    return transaction_point_controller.get_all_transaction_points()

@transaction_point_bp.route("/api/transaction-points/<int:transaction_point_id>", methods=["PUT"])
def update_transaction_point(transaction_point_id):
    """Cập nhật transaction point"""
    return transaction_point_controller.update_transaction_point(transaction_point_id)

@transaction_point_bp.route("/api/transaction-points/<int:transaction_point_id>", methods=["DELETE"])
def delete_transaction_point(transaction_point_id):
    """Xóa transaction point"""
    return transaction_point_controller.delete_transaction_point(transaction_point_id)

@transaction_point_bp.route("/api/transaction-points/search", methods=["GET"])
def search_transaction_points():
    """Tìm kiếm transaction points theo tên"""
    return transaction_point_controller.search_transaction_points()
