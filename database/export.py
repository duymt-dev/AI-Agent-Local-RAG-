import sqlite3
import pandas as pd
import os
from datetime import datetime, timedelta
import pytz
try:
    from apscheduler.schedulers.blocking import BlockingScheduler
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.cron import CronTrigger
    APSCHEDULER_AVAILABLE = True
except ImportError:
    APSCHEDULER_AVAILABLE = False
    print("⚠️ APScheduler chưa được cài đặt. Chạy: pip install APScheduler pytz")

def ensure_views_exist(conn):
    """
    Đảm bảo các VIEW tiếng Việt đã được tạo trong database
    """
    cursor = conn.cursor()
    
    try:
        # View 1: Lịch hẹn (JOIN schedules + customer + work_units)
        # Drop VIEW nếu đã tồn tại để có thể cập nhật
        try:
            cursor.execute('DROP VIEW IF EXISTS vw_lich_hen')
        except sqlite3.OperationalError:
            pass  # VIEW chưa tồn tại
        
        cursor.execute('''
            CREATE VIEW vw_lich_hen AS
            SELECT 
                s.appointment_date AS 'Ngày giờ hẹn',
                s.appointment_time AS 'Giờ hẹn',
                c.customer_name AS 'Tên khách hàng',
                c.customer_phone AS 'Số điện thoại',
                s.officer_name AS 'Cán bộ đăng ký làm việc',
                wu.unit_name AS 'Đơn vị làm việc',
                s.other_info AS 'Ghi chú'
            FROM tbl_schedules s
            LEFT JOIN tbl_customer c ON c.schedule_id = s.id
            LEFT JOIN tbl_work_units wu ON s.work_unit_id = wu.id
        ''')
        
        # View 2: Đánh giá dịch vụ
        try:
            cursor.execute('DROP VIEW IF EXISTS vw_danh_gia')
        except sqlite3.OperationalError:
            pass
        
        cursor.execute('''
            CREATE VIEW IF NOT EXISTS vw_danh_gia AS
            SELECT 
                e.customer_name AS 'Tên khách hàng',
                e.phone AS 'Số điện thoại',
                e.rating_ai_features AS 'ĐG Tính năng AI',
                e.rating_ai_answer AS 'ĐG Câu trả lời AI',
                e.rating_ai_response_time AS 'ĐG Thời gian phản hồi AI',
                e.comment AS 'Nhận xét'
            FROM tbl_evaluation e
        ''')
        
        # View 3: Đơn vị làm việc
        cursor.execute('''
            CREATE VIEW IF NOT EXISTS vw_don_vi_lam_viec AS
            SELECT 
                wu.unit_name AS 'Tên đơn vị',
                wu.created_at AS 'Ngày tạo',
                wu.updated_at AS 'Cập nhật'
            FROM tbl_work_units wu
        ''')
        
        # View 4: Lịch sử trò chuyện
        cursor.execute('''
            CREATE VIEW IF NOT EXISTS vw_lich_su_tro_chuyen AS
            SELECT 
                ch.question AS 'Câu hỏi',
                ch.answer AS 'Câu trả lời'
            FROM tbl_chat_history ch
        ''')
        
        conn.commit()
        print("✓ Đã đảm bảo các VIEW tiếng Việt tồn tại")
    except sqlite3.Error as e:
        print(f"⚠️ Lỗi khi tạo VIEW: {e}")
        raise


def export_sqlite_to_excel(db_path, excel_path=None):
    """
    Xuất dữ liệu từ SQLite database sang file Excel.
    Chỉ xuất các VIEW tiếng Việt (bỏ qua các bảng tbl_*).
    Mỗi VIEW sẽ là 1 sheet trong Excel với tên tiếng Việt.
    """
    if not os.path.exists(db_path):
        print(f"❌ Không tìm thấy file database: {db_path}")
        return

    # Nếu không truyền excel_path, tự tạo tên dựa trên file db
    if excel_path is None:
        base_name = os.path.splitext(db_path)[0]
        excel_path = base_name + "_export.xlsx"

    conn = sqlite3.connect(db_path)

    # Đảm bảo VIEW đã được tạo
    try:
        ensure_views_exist(conn)
    except Exception as e:
        print(f"⚠️ Lỗi khi tạo VIEW: {e}")
        conn.close()
        return

    # Chỉ lấy các VIEW (bỏ qua các bảng tbl_*)
    views = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type = 'view' AND name LIKE 'vw_%';",
        conn
    )['name'].tolist()

    if not views:
        print("⚠️ Database không có VIEW nào để xuất.")
        conn.close()
        return

    # Mapping tên VIEW sang tên sheet tiếng Việt
    view_to_sheet_name = {
        'vw_lich_hen': 'Lịch hẹn',
        'vw_danh_gia': 'Đánh giá dịch vụ',
        'vw_don_vi_lam_viec': 'Đơn vị làm việc',
        'vw_lich_su_tro_chuyen': 'Lịch sử trò chuyện'
    }

    # Tạo thư mục nếu chưa tồn tại
    excel_dir = os.path.dirname(excel_path)
    if excel_dir and not os.path.exists(excel_dir):
        os.makedirs(excel_dir)

    # Ghi từng VIEW vào 1 sheet Excel với tên tiếng Việt
    exported_count = 0
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        for view_name in views:
            try:
                # Lấy tên sheet tiếng Việt, nếu không có thì dùng tên VIEW
                sheet_name = view_to_sheet_name.get(view_name, view_name)
                # Excel giới hạn tên sheet 31 ký tự
                sheet_name = sheet_name[:31]
                
                print(f"📄 Xuất VIEW: {view_name} -> Sheet: {sheet_name} ...")
                df = pd.read_sql_query(f"SELECT * FROM {view_name}", conn)
                
                # Loại bỏ các cột id, created_at, updated_at nếu có (phòng trường hợp VIEW có)
                columns_to_drop = ['id', 'created_at', 'updated_at']
                for col in columns_to_drop:
                    if col in df.columns:
                        df = df.drop(columns=[col])
                
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                exported_count += 1
            except Exception as e:
                print(f"⚠️ Lỗi khi xuất VIEW {view_name}: {e}")

    conn.close()
    print(f"✅ Đã xuất {exported_count} VIEW vào file Excel: {excel_path}")
    return excel_path


def get_daily_filename(base_name="coopbank_export", target_date=None):
    """
    Tạo tên file theo ngày: dd-mm-yy
    Ví dụ: coopbank_export_25-11-24.xlsx
    
    Args:
        base_name: Tên cơ bản cho file
        target_date: Ngày đích (datetime object), nếu None thì dùng ngày hiện tại
    """
    if target_date is None:
        target_date = datetime.now(pytz.timezone('Asia/Ho_Chi_Minh'))
    
    date_str = target_date.strftime("%d-%m-%y")
    return f"{base_name}_{date_str}.xlsx"


def get_weekly_filename(base_name="coopbank_export", target_date=None):
    """
    Tạo tên file theo tuần: week-month-year
    Ví dụ: coopbank_export_week47-11-2024.xlsx
    
    Args:
        base_name: Tên cơ bản cho file
        target_date: Ngày đích (datetime object), nếu None thì dùng ngày hiện tại
    """
    if target_date is None:
        target_date = datetime.now(pytz.timezone('Asia/Ho_Chi_Minh'))
    
    # Tính số tuần trong năm (ISO week)
    week_number = target_date.isocalendar()[1]
    month = target_date.month
    year = target_date.year
    return f"{base_name}_week{week_number}-{month}-{year}.xlsx"


def get_monthly_filename(base_name="coopbank_export", target_date=None):
    """
    Tạo tên file theo tháng: month-year
    Ví dụ: coopbank_export_11-2024.xlsx
    
    Args:
        base_name: Tên cơ bản cho file
        target_date: Ngày đích (datetime object), nếu None thì dùng ngày hiện tại
    """
    if target_date is None:
        target_date = datetime.now(pytz.timezone('Asia/Ho_Chi_Minh'))
    
    month_year = target_date.strftime("%m-%Y")
    return f"{base_name}_{month_year}.xlsx"


def export_with_auto_naming(db_path, export_type="all", base_name="coopbank_export", exports_dir=None):
    """
    Xuất database với tên file tự động theo ngày/tuần/tháng.
    
    Args:
        db_path: Đường dẫn đến file database
        export_type: Loại export - "daily", "weekly", "monthly", hoặc "all"
        base_name: Tên cơ bản cho file (mặc định: "coopbank_export")
        exports_dir: Thư mục lưu file (mặc định: exports/ trong cùng thư mục với db)
    """
    if not os.path.exists(db_path):
        print(f"❌ Không tìm thấy file database: {db_path}")
        return []

    # Tạo thư mục exports nếu chưa có
    if exports_dir is None:
        db_dir = os.path.dirname(os.path.abspath(db_path))
        exports_dir = os.path.join(db_dir, "exports")
    
    # Tạo các thư mục con
    daily_dir = os.path.join(exports_dir, "daily")
    weekly_dir = os.path.join(exports_dir, "weekly")
    monthly_dir = os.path.join(exports_dir, "monthly")
    
    exported_files = []
    
    # Lấy thời gian hiện tại theo múi giờ Việt Nam
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now_vn = datetime.now(vn_tz)
    
    # Export theo ngày
    if export_type in ["daily", "all"]:
        daily_file = get_daily_filename(base_name, now_vn)
        daily_path = os.path.join(daily_dir, daily_file)
        os.makedirs(daily_dir, exist_ok=True)
        print(f"\n📅 Export theo NGÀY: {daily_file}")
        export_sqlite_to_excel(db_path, daily_path)
        exported_files.append(("daily", daily_path))
    
    # Export theo tuần
    if export_type in ["weekly", "all"]:
        weekly_file = get_weekly_filename(base_name, now_vn)
        weekly_path = os.path.join(weekly_dir, weekly_file)
        os.makedirs(weekly_dir, exist_ok=True)
        print(f"\n📆 Export theo TUẦN: {weekly_file}")
        export_sqlite_to_excel(db_path, weekly_path)
        exported_files.append(("weekly", weekly_path))
    
    # Export theo tháng
    if export_type in ["monthly", "all"]:
        monthly_file = get_monthly_filename(base_name, now_vn)
        monthly_path = os.path.join(monthly_dir, monthly_file)
        os.makedirs(monthly_dir, exist_ok=True)
        print(f"\n📊 Export theo THÁNG: {monthly_file}")
        export_sqlite_to_excel(db_path, monthly_path)
        exported_files.append(("monthly", monthly_path))
    
    return exported_files


def get_existing_files_in_folder(folder_path, base_name):
    """
    Lấy danh sách các file đã tồn tại trong folder và trả về set các ngày/tuần/tháng đã có
    """
    existing_dates = set()
    if not os.path.exists(folder_path):
        return existing_dates
    
    for filename in os.listdir(folder_path):
        if filename.startswith(base_name) and filename.endswith('.xlsx'):
            # Parse tên file để lấy ngày/tuần/tháng
            try:
                if '_week' in filename:
                    # Format: coopbank_export_week47-11-2024.xlsx
                    parts = filename.replace(f"{base_name}_week", "").replace(".xlsx", "").split("-")
                    if len(parts) >= 3:
                        week_num = int(parts[0])
                        month = int(parts[1])
                        year = int(parts[2])
                        existing_dates.add(('weekly', week_num, month, year))
                elif len(filename.split('_')) == 3:
                    # Format: coopbank_export_25-11-24.xlsx (daily)
                    date_part = filename.replace(f"{base_name}_", "").replace(".xlsx", "")
                    parts = date_part.split("-")
                    if len(parts) == 3:
                        day = int(parts[0])
                        month = int(parts[1])
                        year = 2000 + int(parts[2])  # Convert yy to yyyy
                        existing_dates.add(('daily', day, month, year))
                elif len(filename.split('_')) == 2:
                    # Format: coopbank_export_11-2024.xlsx (monthly)
                    date_part = filename.replace(f"{base_name}_", "").replace(".xlsx", "")
                    parts = date_part.split("-")
                    if len(parts) == 2:
                        month = int(parts[0])
                        year = int(parts[1])
                        existing_dates.add(('monthly', month, year))
            except (ValueError, IndexError):
                continue
    
    return existing_dates


def get_dates_from_database(db_path):
    """
    Lấy tất cả các ngày có dữ liệu từ database dựa trên created_at và updated_at
    Trả về: (daily_dates, weekly_dates, monthly_dates)
    """
    if not os.path.exists(db_path):
        return set(), set(), set()
    
    conn = sqlite3.connect(db_path)
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    
    daily_dates = set()
    weekly_dates = set()
    monthly_dates = set()
    
    # Danh sách các bảng có created_at hoặc updated_at
    # Chỉ quét các bảng còn lại sau khi đã loại bỏ:
    # - tbl_services (đã xóa - thông tin mặc định)
    # - tbl_transaction_points (đã xóa - thông tin mặc định)
    tables_with_dates = [
        'tbl_schedules',  # Lịch hẹn làm việc
        'tbl_customer',  # Thông tin khách hàng
        'tbl_evaluation',  # Đánh giá dịch vụ
        'tbl_chat_history'  # Lịch sử chat
    ]
    
    for table_name in tables_with_dates:
        try:
            # Kiểm tra xem bảng có tồn tại không
            cursor = conn.cursor()
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            if not cursor.fetchone():
                continue
            
            # Lấy tất cả các cột của bảng
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [row[1] for row in cursor.fetchall()]
            
            # Tìm cột created_at hoặc updated_at
            date_columns = []
            if 'created_at' in columns:
                date_columns.append('created_at')
            if 'updated_at' in columns:
                date_columns.append('updated_at')
            
            if not date_columns:
                continue
            
            # Lấy tất cả các ngày từ các cột này
            for date_col in date_columns:
                try:
                    query = f"SELECT DISTINCT {date_col} FROM {table_name} WHERE {date_col} IS NOT NULL AND {date_col} != ''"
                    cursor.execute(query)
                    rows = cursor.fetchall()
                    
                    for row in rows:
                        date_str = row[0]
                        if not date_str:
                            continue
                        
                        try:
                            # Parse date string (có thể là 'YYYY-MM-DD HH:MM:SS' hoặc 'YYYY-MM-DD')
                            if ' ' in date_str:
                                date_part = date_str.split(' ')[0]
                            else:
                                date_part = date_str
                            
                            # Parse date
                            if len(date_part.split('-')) == 3:
                                year, month, day = map(int, date_part.split('-'))
                                date_obj = datetime(year, month, day)
                                date_obj = vn_tz.localize(date_obj)
                                
                                # Thêm vào daily_dates
                                daily_dates.add((day, month, year))
                                
                                # Thêm vào weekly_dates (tính tuần)
                                week_num = date_obj.isocalendar()[1]
                                weekly_dates.add((week_num, month, year))
                                
                                # Thêm vào monthly_dates
                                monthly_dates.add((month, year))
                        except (ValueError, IndexError):
                            continue
                except sqlite3.Error as e:
                    print(f"⚠️ Lỗi khi query {table_name}.{date_col}: {e}")
                    continue
        except sqlite3.Error as e:
            print(f"⚠️ Lỗi khi xử lý bảng {table_name}: {e}")
            continue
    
    conn.close()
    return daily_dates, weekly_dates, monthly_dates


def check_and_export_missed_exports(db_path, base_name="coopbank_export", exports_dir=None):
    """
    Quét qua các folder daily, weekly, monthly và export bổ sung các file còn thiếu
    dựa trên dữ liệu created_at và updated_at trong database
    """
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now = datetime.now(vn_tz)
    
    if exports_dir is None:
        db_dir = os.path.dirname(os.path.abspath(db_path))
        exports_dir = os.path.join(db_dir, "exports")
    
    daily_dir = os.path.join(exports_dir, "daily")
    weekly_dir = os.path.join(exports_dir, "weekly")
    monthly_dir = os.path.join(exports_dir, "monthly")
    
    os.makedirs(daily_dir, exist_ok=True)
    os.makedirs(weekly_dir, exist_ok=True)
    os.makedirs(monthly_dir, exist_ok=True)
    
    print("\n" + "="*60)
    print("🔍 KIỂM TRA VÀ EXPORT FILE ĐÃ BỎ LỠ")
    print("="*60)
    
    # 1. Lấy danh sách file đã tồn tại
    print("📂 Đang quét các folder để tìm file đã tồn tại...")
    existing_daily = get_existing_files_in_folder(daily_dir, base_name)
    existing_weekly = get_existing_files_in_folder(weekly_dir, base_name)
    existing_monthly = get_existing_files_in_folder(monthly_dir, base_name)
    
    print(f"   ✓ Đã tìm thấy {len(existing_daily)} file daily")
    print(f"   ✓ Đã tìm thấy {len(existing_weekly)} file weekly")
    print(f"   ✓ Đã tìm thấy {len(existing_monthly)} file monthly")
    
    # 2. Lấy danh sách ngày/tuần/tháng có dữ liệu từ database
    print("\n📊 Đang quét database để tìm các ngày có dữ liệu...")
    db_daily_dates, db_weekly_dates, db_monthly_dates = get_dates_from_database(db_path)
    
    print(f"   ✓ Tìm thấy {len(db_daily_dates)} ngày có dữ liệu")
    print(f"   ✓ Tìm thấy {len(db_weekly_dates)} tuần có dữ liệu")
    print(f"   ✓ Tìm thấy {len(db_monthly_dates)} tháng có dữ liệu")
    
    # 3. So sánh và export các file còn thiếu - DAILY
    print("\n📅 Kiểm tra file DAILY còn thiếu...")
    missing_daily_count = 0
    for day, month, year in db_daily_dates:
        if ('daily', day, month, year) not in existing_daily:
            try:
                target_date = datetime(year, month, day, 23, 59, 59)
                target_date = vn_tz.localize(target_date)
                
                # Không export ngày tương lai
                if target_date > now:
                    continue
                
                daily_file = get_daily_filename(base_name, target_date)
                daily_path = os.path.join(daily_dir, daily_file)
                
                print(f"   📅 Thiếu file: {daily_file} (ngày {day:02d}/{month:02d}/{year})")
                export_sqlite_to_excel(db_path, daily_path)
                print(f"   ✅ Đã export: {daily_file}")
                missing_daily_count += 1
            except Exception as e:
                print(f"   ⚠️ Lỗi khi export {day:02d}/{month:02d}/{year}: {e}")
    
    if missing_daily_count == 0:
        print("   ✓ Không có file daily nào bị thiếu")
    
    # 4. So sánh và export các file còn thiếu - WEEKLY
    print("\n📆 Kiểm tra file WEEKLY còn thiếu...")
    missing_weekly_count = 0
    
    # Tạo set các tuần từ daily_dates để đảm bảo tính chính xác
    weekly_from_daily = set()
    for day, month, year in db_daily_dates:
        try:
            date_obj = datetime(year, month, day)
            date_obj = vn_tz.localize(date_obj)
            week_num = date_obj.isocalendar()[1]
            # Lấy tháng của Chủ nhật tuần đó
            days_to_sunday = (6 - date_obj.weekday()) % 7
            if days_to_sunday == 0 and date_obj.weekday() == 6:
                # Đã là Chủ nhật
                sunday_month = month
            else:
                # Tìm Chủ nhật
                sunday = date_obj + timedelta(days=days_to_sunday)
                sunday_month = sunday.month
            weekly_from_daily.add((week_num, sunday_month, year))
        except:
            continue
    
    # Kết hợp với weekly_dates từ database
    all_weekly_dates = db_weekly_dates.union(weekly_from_daily)
    
    for week_num, month, year in all_weekly_dates:
        if ('weekly', week_num, month, year) not in existing_weekly:
            try:
                # Tìm một ngày bất kỳ trong tuần đó để tính Chủ nhật
                # Sử dụng ngày 1 tháng đó làm điểm bắt đầu
                test_date = datetime(year, month, 1)
                test_date = vn_tz.localize(test_date)
                
                # Tìm Chủ nhật của tuần chứa test_date
                days_to_sunday = (6 - test_date.weekday()) % 7
                if days_to_sunday == 0 and test_date.weekday() == 6:
                    sunday = test_date
                else:
                    sunday = test_date + timedelta(days=days_to_sunday)
                
                # Kiểm tra xem Chủ nhật này có đúng tuần không
                if sunday.isocalendar()[1] != week_num:
                    # Điều chỉnh để tìm đúng tuần
                    # Tìm thứ 2 của tuần đó
                    monday_of_week = sunday - timedelta(days=6)
                    # Tính lại từ thứ 2
                    iso_year, iso_week, iso_weekday = monday_of_week.isocalendar()
                    if iso_week != week_num:
                        # Điều chỉnh
                        diff_weeks = week_num - iso_week
                        monday_of_week = monday_of_week + timedelta(weeks=diff_weeks)
                    sunday = monday_of_week + timedelta(days=6)
                
                sunday = sunday.replace(hour=23, minute=59, second=59, microsecond=0)
                
                # Không export tuần tương lai
                if sunday > now:
                    continue
                
                weekly_file = get_weekly_filename(base_name, sunday)
                weekly_path = os.path.join(weekly_dir, weekly_file)
                
                print(f"   📆 Thiếu file: {weekly_file} (Tuần {week_num} - {month:02d}/{year})")
                export_sqlite_to_excel(db_path, weekly_path)
                print(f"   ✅ Đã export: {weekly_file}")
                missing_weekly_count += 1
            except Exception as e:
                print(f"   ⚠️ Lỗi khi export tuần {week_num} - {month:02d}/{year}: {e}")
    
    if missing_weekly_count == 0:
        print("   ✓ Không có file weekly nào bị thiếu")
    
    # 5. So sánh và export các file còn thiếu - MONTHLY
    print("\n📊 Kiểm tra file MONTHLY còn thiếu...")
    missing_monthly_count = 0
    for month, year in db_monthly_dates:
        if ('monthly', month, year) not in existing_monthly:
            try:
                # Tìm ngày cuối tháng
                if month == 12:
                    last_day = 31
                else:
                    next_month = datetime(year, month + 1, 1)
                    last_day = (next_month - timedelta(days=1)).day
                
                target_date = datetime(year, month, last_day, 23, 59, 59)
                target_date = vn_tz.localize(target_date)
                
                # Không export tháng tương lai
                if target_date > now:
                    continue
                
                monthly_file = get_monthly_filename(base_name, target_date)
                monthly_path = os.path.join(monthly_dir, monthly_file)
                
                print(f"   📊 Thiếu file: {monthly_file} (tháng {month:02d}/{year})")
                export_sqlite_to_excel(db_path, monthly_path)
                print(f"   ✅ Đã export: {monthly_file}")
                missing_monthly_count += 1
            except Exception as e:
                print(f"   ⚠️ Lỗi khi export tháng {month:02d}/{year}: {e}")
    
    if missing_monthly_count == 0:
        print("   ✓ Không có file monthly nào bị thiếu")
    
    print("\n" + "="*60)
    print(f"✅ HOÀN TẤT: Đã export bổ sung {missing_daily_count} file daily, {missing_weekly_count} file weekly, {missing_monthly_count} file monthly")
    print("="*60)


def scheduled_daily_export(db_path, base_name="coopbank_export", exports_dir=None):
    """
    Hàm được gọi tự động vào 17h30 mỗi ngày để export file ngày
    """
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now = datetime.now(vn_tz)
    
    print(f"\n{'='*60}")
    print(f"⏰ [AUTO EXPORT - DAILY] {now.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"{'='*60}")
    
    export_with_auto_naming(db_path, export_type="daily", base_name=base_name, exports_dir=exports_dir)
    
    print(f"✅ Hoàn tất export ngày: {now.strftime('%d/%m/%Y')}")


def scheduled_weekly_export(db_path, base_name="coopbank_export", exports_dir=None):
    """
    Hàm được gọi tự động vào 17h30 thứ 6 mỗi tuần để export file tuần
    """
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now = datetime.now(vn_tz)
    
    print(f"\n{'='*60}")
    print(f"⏰ [AUTO EXPORT - WEEKLY] {now.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"{'='*60}")
    
    export_with_auto_naming(db_path, export_type="weekly", base_name=base_name, exports_dir=exports_dir)
    
    print(f"✅ Hoàn tất export tuần: Tuần {now.isocalendar()[1]} - {now.strftime('%m/%Y')}")


def scheduled_monthly_export(db_path, base_name="coopbank_export", exports_dir=None):
    """
    Hàm được gọi tự động vào 17h30 ngày cuối tháng để export file tháng
    """
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now = datetime.now(vn_tz)
    
    print(f"\n{'='*60}")
    print(f"⏰ [AUTO EXPORT - MONTHLY] {now.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"{'='*60}")
    
    export_with_auto_naming(db_path, export_type="monthly", base_name=base_name, exports_dir=exports_dir)
    
    print(f"✅ Hoàn tất export tháng: {now.strftime('%m/%Y')}")


def start_auto_export_scheduler(db_path, base_name="coopbank_export", exports_dir=None, background=False):
    """
    Khởi động scheduler để tự động export theo lịch trình giờ hành chính:
    - File ngày: 17h30 mỗi ngày
    - File tuần: 17h30 thứ 6 mỗi tuần
    - File tháng: 17h30 ngày cuối tháng
    
    Tất cả theo múi giờ Việt Nam (Asia/Ho_Chi_Minh)
    
    Args:
        db_path: Đường dẫn đến database
        base_name: Tên cơ bản cho file export
        exports_dir: Thư mục lưu file export
        background: Nếu True, dùng BackgroundScheduler (cho thread), False dùng BlockingScheduler (cho standalone)
    """
    if not APSCHEDULER_AVAILABLE:
        print("❌ Lỗi: APScheduler chưa được cài đặt!")
        print("📦 Vui lòng cài đặt: pip install APScheduler pytz")
        return None
    
    vn_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    
    # Chọn loại scheduler: BackgroundScheduler cho thread, BlockingScheduler cho standalone
    if background:
        scheduler = BackgroundScheduler(timezone=vn_tz)
    else:
        scheduler = BlockingScheduler(timezone=vn_tz)
    
    # Lên lịch export ngày: 17h30 mỗi ngày
    scheduler.add_job(
        scheduled_daily_export,
        trigger=CronTrigger(hour=17, minute=30, timezone=vn_tz),
        args=[db_path, base_name, exports_dir],
        id='daily_export',
        name='Export hàng ngày lúc 17h30',
        replace_existing=True
    )
    
    # Lên lịch export tuần: 17h30 thứ 6 (day_of_week=4 là thứ 6, 0=Thứ 2, 6=Chủ nhật)
    scheduler.add_job(
        scheduled_weekly_export,
        trigger=CronTrigger(day_of_week=4, hour=17, minute=30, timezone=vn_tz),
        args=[db_path, base_name, exports_dir],
        id='weekly_export',
        name='Export hàng tuần lúc 17h30 thứ 6',
        replace_existing=True
    )
    
    # Lên lịch export tháng: 17h30 ngày cuối tháng
    # Sử dụng 'last' để chỉ định ngày cuối tháng
    scheduler.add_job(
        scheduled_monthly_export,
        trigger=CronTrigger(day='last', hour=17, minute=30, timezone=vn_tz),
        args=[db_path, base_name, exports_dir],
        id='monthly_export',
        name='Export hàng tháng lúc 17h30 ngày cuối tháng',
        replace_existing=True
    )
    
    # Kiểm tra và export các file đã bỏ lỡ trước khi khởi động scheduler
    check_and_export_missed_exports(db_path, base_name, exports_dir)
    
    print("="*60)
    print("🚀 AUTO EXPORT SCHEDULER ĐÃ KHỞI ĐỘNG")
    print("="*60)
    print("📅 Lịch trình (Giờ hành chính):")
    print("   - Export NGÀY: 17h30 mỗi ngày")
    print("   - Export TUẦN: 17h30 thứ 6 mỗi tuần")
    print("   - Export THÁNG: 17h30 ngày cuối tháng")
    print(f"🌏 Múi giờ: Asia/Ho_Chi_Minh (UTC+7)")
    if background:
        # BackgroundScheduler: chỉ cần start, không block
        scheduler.start()
        print("⏳ Scheduler đang chạy trong background...")
        return scheduler
    else:
        # BlockingScheduler: block thread, cần Ctrl+C để dừng
        print("⏳ Đang chạy... (Nhấn Ctrl+C để dừng)")
        print("="*60)
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            print("\n" + "="*60)
            print("⏹️  Đã dừng Auto Export Scheduler")
            print("="*60)
            scheduler.shutdown()
        return scheduler

# === Ví dụ chạy ===
if __name__ == "__main__":
    import sys
    
    # Lấy đường dẫn tuyệt đối dựa trên thư mục hiện tại của file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    db_file = os.path.join(current_dir, "coopbank.db")
    
    # Kiểm tra tham số dòng lệnh
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "auto" or command == "schedule":
            # Chạy auto export scheduler
            start_auto_export_scheduler(db_file)
        elif command in ["daily", "weekly", "monthly", "all"]:
            # Export thủ công
            export_type = command
            print("=" * 60)
            print("🚀 BẮT ĐẦU EXPORT DATABASE (THỦ CÔNG)")
            print("=" * 60)
            print(f"📂 Database: {db_file}")
            print(f"📋 Loại export: {export_type}")
            print("=" * 60)
            
            # Export với tên file tự động
            exported_files = export_with_auto_naming(db_file, export_type=export_type)
            
            print("\n" + "=" * 60)
            print("✅ HOÀN TẤT EXPORT")
            print("=" * 60)
            print(f"📁 Đã tạo {len(exported_files)} file:")
            for file_type, file_path in exported_files:
                print(f"   - {file_type}: {file_path}")
            print("=" * 60)
        else:
            print("⚠️ Lệnh không hợp lệ!")
            print("Cách sử dụng:")
            print("  python export.py              - Export tất cả (daily, weekly, monthly)")
            print("  python export.py daily        - Chỉ export theo ngày")
            print("  python export.py weekly       - Chỉ export theo tuần")
            print("  python export.py monthly      - Chỉ export theo tháng")
            print("  python export.py all          - Export tất cả")
            print("  python export.py auto         - Khởi động auto export scheduler")
            print("  python export.py schedule     - Khởi động auto export scheduler")
    else:
        # Mặc định: export tất cả
        export_type = "all"
        print("=" * 60)
        print("🚀 BẮT ĐẦU EXPORT DATABASE")
        print("=" * 60)
        print(f"📂 Database: {db_file}")
        print(f"📋 Loại export: {export_type}")
        print("=" * 60)
        
        # Export với tên file tự động
        exported_files = export_with_auto_naming(db_file, export_type=export_type)
        
        print("\n" + "=" * 60)
        print("✅ HOÀN TẤT EXPORT")
        print("=" * 60)
        print(f"📁 Đã tạo {len(exported_files)} file:")
        for file_type, file_path in exported_files:
            print(f"   - {file_type}: {file_path}")
        print("=" * 60)
        print("\n💡 Gợi ý: Chạy 'python export.py auto' để bật auto export scheduler")
        print("=" * 60)
