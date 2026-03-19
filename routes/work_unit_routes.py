from flask import Blueprint
from controllers.work_unit_controller import WorkUnitController

work_unit_bp = Blueprint('work_unit', __name__)
work_unit_controller = WorkUnitController()


@work_unit_bp.route("/api/work-units", methods=["GET"])
def get_all_work_units():
    return work_unit_controller.get_all_work_units()
























