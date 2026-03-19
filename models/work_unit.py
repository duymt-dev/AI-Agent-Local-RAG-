from models import BaseModel
from utils.datetime_helper import get_vietnam_now_str


class WorkUnit(BaseModel):
    """Model đại diện bảng `tbl_work_units`."""

    def __init__(self, unit_name, id=None, created_at=None, updated_at=None):
        self.id = id
        self.unit_name = unit_name
        self.created_at = created_at
        self.updated_at = updated_at

    def save(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        now = get_vietnam_now_str()
        if self.id:
            cursor.execute(
                '''
                UPDATE tbl_work_units
                SET unit_name = ?, updated_at = ?
                WHERE id = ?
                ''',
                (self.unit_name, now, self.id),
            )
        else:
            cursor.execute(
                '''
                INSERT INTO tbl_work_units (unit_name, created_at, updated_at)
                VALUES (?, ?, ?)
                ''',
                (self.unit_name, now, now),
            )
            self.id = cursor.lastrowid
            self.created_at = now

        self.updated_at = now
        conn.commit()
        conn.close()
        return self

    def delete(self):
        if not self.id:
            return False

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tbl_work_units WHERE id = ?', (self.id,))
        conn.commit()
        conn.close()
        return True

    @classmethod
    def find_by_id(cls, work_unit_id):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_work_units WHERE id = ?', (work_unit_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return cls(
            unit_name=row['unit_name'],
            id=row['id'],
            created_at=row['created_at'],
            updated_at=row['updated_at'],
        )

    @classmethod
    def get_all(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tbl_work_units ORDER BY unit_name ASC')
        rows = cursor.fetchall()
        conn.close()

        return [
            cls(
                unit_name=row['unit_name'],
                id=row['id'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
            )
            for row in rows
        ]

    def to_dict(self):
        return {
            'id': self.id,
            'unit_name': self.unit_name,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
        }

