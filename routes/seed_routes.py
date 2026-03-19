from flask import Blueprint, jsonify, request
from database.seed import DatabaseSeeder
from database import init_database

seed_bp = Blueprint('seed', __name__)

@seed_bp.route("/api/seed", methods=["GET", "POST"])
def seed_work_units():
    try:
        # Mặc định reset = true; có thể tắt bằng ?reset=false
        reset = request.args.get('reset', 'true').lower() == 'true'

        init_database()

        seeder = DatabaseSeeder()

        if reset:
            # Xóa dữ liệu liên quan (tránh lỗi khóa ngoại)
            try:
                seeder.cursor.execute("DELETE FROM tbl_customer")
            except Exception:
                pass
            try:
                seeder.cursor.execute("DELETE FROM tbl_evaluation")
            except Exception:
                pass
            try:
                seeder.cursor.execute("DELETE FROM tbl_schedules")
            except Exception:
                pass
            try:
                seeder.cursor.execute("DELETE FROM tbl_work_units")
            except Exception:
                pass

        seeder.seed_work_units()
        seeder.conn.commit()
        seeder.conn.close()

        return jsonify({
            "success": True,
            "message": "Seed work units thành công",
            "reset": reset
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500













