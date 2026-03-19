import sys
import os
# Thêm thư mục cha vào path để import được
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_db_connection
from utils.datetime_helper import get_vietnam_now_str

class DatabaseSeeder:
    """
    Class để quản lý việc seed dữ liệu mẫu vào database
    """
    
    def __init__(self):
        self.conn = get_db_connection()
        self.cursor = self.conn.cursor()
    
    def seed_work_units(self):
        """Seed dữ liệu cho bảng đơn vị làm việc."""
        now = get_vietnam_now_str()
        work_units = [
            ("Ban Đảng Đoàn", now, now),
            ("Ban kiểm soát", now, now),
            ("Ban Nguồn vốn và Thị trường tài chính", now, now),
            ("Ban Pháp chế và Kiểm soát tuân thủ", now, now),
            ("Ban Quản lý rủi ro", now, now),
            ("Ban Tái cơ cấu và Chiến lược phát triển", now, now),
            ("Ban Tài chính Kế toán", now, now),
            ("Ban Thư ký - Đối ngoại và Truyền thông - Thương hiệu", now, now),
            ("Ban Tổng giám đốc", now, now),
            ("Hội Đồng Quản Trị", now, now),
            ("Khối Khách hàng DN&CN", now, now),
            ("Khối Nhân sự và Đào tạo", now, now),
            ("Khối QTDND Thành viên", now, now),
            ("Phòng Kiểm toán nội bộ", now, now),
            ("Phòng Quản lý tài sản & Xây dựng cơ bản", now, now),
            ("Phòng Thanh toán", now, now),
            ("Trung tâm Công nghệ thông tin", now, now),
            ("Trung tâm Thẻ và Dịch vụ Ngân hàng Số", now, now),
            ("Văn phòng", now, now),
            ("Khác", now, now),
        ]

        self.cursor.executemany(
            "INSERT OR IGNORE INTO tbl_work_units (unit_name, created_at, updated_at) VALUES (?, ?, ?)",
            work_units,
        )

    def seed_schedules(self):
        """Thêm dữ liệu mẫu cho bảng schedules"""
        # Các bảng dịch vụ/điểm giao dịch không còn được seed nên bỏ qua phần này.
        return
    
    def seed_customers(self):
        """Thêm dữ liệu mẫu cho bảng customers"""
        return
    
    def seed_evaluations(self):
        """Thêm dữ liệu mẫu cho bảng evaluations"""
        return
    
    def seed_all(self):
        """Seed tất cả dữ liệu mẫu theo thứ tự đúng"""
        try:
            self.seed_work_units()
            self.seed_schedules()
            self.seed_customers()
            self.seed_evaluations()
            
            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()
        finally:
            self.conn.close()
    
    def clear_all_data(self):
        """Xóa tất cả dữ liệu (để test)"""
        tables = ['tbl_customer', 'tbl_schedules', 'tbl_work_units']
        
        try:
            for table in tables:
                self.cursor.execute(f"DELETE FROM {table}")
            
            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()
        finally:
            self.conn.close()

# Convenience functions
def seed_database():
    """Function để gọi từ nơi khác"""
    seeder = DatabaseSeeder()
    seeder.seed_all()

def clear_database():
    """Function để xóa dữ liệu"""
    seeder = DatabaseSeeder()
    seeder.clear_all_data()

def seed_specific_table(table_name):
    """Seed một bảng cụ thể"""
    seeder = DatabaseSeeder()
    
    if table_name == 'work_units':
        seeder.seed_work_units()
    elif table_name == 'schedules':
        seeder.seed_schedules()
    elif table_name == 'customers':
        seeder.seed_customers()
    elif table_name == 'evaluations':
        seeder.seed_evaluations()
    else:
        return
    
    seeder.conn.commit()
    seeder.conn.close()

# THÊM PHẦN NÀY ĐỂ CÓ THỂ CHẠY TRỰC TIẾP
def show_help():
    pass

def main():
    """Main function để chạy script trực tiếp"""
    # Khởi tạo database trước
    from database import init_database
    init_database()
    
    # Xử lý arguments
    if len(sys.argv) == 1:
        # Không có argument -> seed all
        seed_database()
    else:
        command = sys.argv[1].lower()
        
        if command in ['all', 'seed']:
            seed_database()
            
        elif command == 'clear':
            clear_database()
                
        elif command in ['workunits', 'work_units', 'workunit', 'units']:
            seed_specific_table('work_units')
            
        elif command == 'schedules':
            seed_specific_table('schedules')
            
        elif command == 'customers':
            seed_specific_table('customers')
            
        elif command == 'evaluations':
            seed_specific_table('evaluations')
            
        elif command == 'help':
            show_help()
            
        else:
            show_help()

if __name__ == "__main__":
    main()
