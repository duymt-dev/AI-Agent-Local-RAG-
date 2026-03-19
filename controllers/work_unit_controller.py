from flask import jsonify
from services.work_unit_service import WorkUnitService


class WorkUnitController:
    def __init__(self):
        self.work_unit_service = WorkUnitService()

    def get_all_work_units(self):
        try:
            work_units = self.work_unit_service.get_all_work_units()
            return (
                jsonify(
                    {
                        'success': True,
                        'data': work_units,
                        'count': len(work_units),
                    }
                ),
                200,
            )
        except Exception as exc:
            return (
                jsonify(
                    {
                        'success': False,
                        'message': str(exc),
                    }
                ),
                500,
            )
























