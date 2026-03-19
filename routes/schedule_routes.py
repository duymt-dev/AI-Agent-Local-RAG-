from flask import Blueprint
from controllers.schedule_controller import ScheduleController

# Tạo blueprint cho schedule routes
schedule_bp = Blueprint('schedule', __name__)

schedule_controller = ScheduleController()

@schedule_bp.route("/api/schedule", methods=["POST"])
def create_appointment():
    """Tạo lịch hẹn mới"""
    return schedule_controller.create_appointment()

@schedule_bp.route("/api/schedule/<int:appointment_id>", methods=["GET"])
def get_appointment(appointment_id):
    """Lấy thông tin lịch hẹn theo ID"""
    return schedule_controller.get_appointment(appointment_id)

@schedule_bp.route("/api/schedule", methods=["GET"])
def get_all_appointments():
    """Lấy danh sách tất cả lịch hẹn"""
    return schedule_controller.get_all_appointments()

@schedule_bp.route("/api/schedule/<int:appointment_id>", methods=["PUT"])
def update_appointment(appointment_id):
    """Cập nhật lịch hẹn"""
    return schedule_controller.update_appointment(appointment_id)

@schedule_bp.route("/api/schedule/<int:appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    """Xóa lịch hẹn"""
    return schedule_controller.delete_appointment(appointment_id)

@schedule_bp.route("/api/schedule/date", methods=["GET"])
def get_appointments_by_date():
    """Lấy lịch hẹn theo ngày"""
    return schedule_controller.get_appointments_by_date()