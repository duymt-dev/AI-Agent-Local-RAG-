import sqlite3
from models.work_unit import WorkUnit


class WorkUnitService:
    """Service layer cho bảng tbl_work_units."""

    def __init__(self):
        self.db_path = "database/coopbank.db"

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def get_all_work_units(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM tbl_work_units ORDER BY unit_name ASC')
            rows = cursor.fetchall()
            return [
                {
                    'id': row['id'],
                    'unit_name': row['unit_name'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at'],
                }
                for row in rows
            ]
        except Exception as exc:
            raise Exception(f"Lỗi khi lấy danh sách đơn vị: {exc}") from exc
        finally:
            conn.close()

    def get_work_unit_by_id(self, work_unit_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM tbl_work_units WHERE id = ?', (work_unit_id,))
            row = cursor.fetchone()
            if not row:
                return None
            work_unit = WorkUnit(row['unit_name'], row['id'])
            work_unit.created_at = row['created_at']
            work_unit.updated_at = row['updated_at']
            return work_unit.to_dict()
        except Exception as exc:
            raise Exception(f"Lỗi khi lấy thông tin đơn vị: {exc}") from exc
        finally:
            conn.close()
























