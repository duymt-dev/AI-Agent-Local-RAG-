import sqlite3
import os


def get_db_connection():
    """Get database connection"""
    # Use absolute path relative to this file, and ensure directory exists
    db_dir = os.path.dirname(__file__)
    db_path = os.path.join(db_dir, "coopbank.db")
    os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """
    Initialize database with tables.
    
    Database lưu trữ:
    1. tbl_schedules - Lịch hẹn làm việc
    2. tbl_customer - Thông tin khách hàng (liên kết với schedules)
    3. tbl_evaluation - Đánh giá dịch vụ từ khách hàng
    4. tbl_chat_history - Lịch sử trò chuyện với AI
    5. tbl_work_units - Danh sách đơn vị làm việc
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tạo bảng đơn vị làm việc
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tbl_work_units (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            unit_name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tạo bảng lịch hẹn (tham chiếu work_unit_id)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tbl_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_date TIMESTAMP NOT NULL,
            other_info TEXT,
            work_unit_id INTEGER,
            officer_name TEXT,
            appointment_time TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tạo bảng khách hàng (liên kết với schedules)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tbl_customer (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT,
            schedule_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (schedule_id) REFERENCES tbl_schedules (id)
        )
    ''')
    
    # Tạo bảng đánh giá dịch vụ
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tbl_evaluation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            comment TEXT,
            rating_ai_features INTEGER CHECK (rating_ai_features IS NULL OR (rating_ai_features >= 1 AND rating_ai_features <= 5)),
            rating_ai_answer INTEGER CHECK (rating_ai_answer IS NULL OR (rating_ai_answer >= 1 AND rating_ai_answer <= 5)),
            rating_ai_response_time INTEGER CHECK (rating_ai_response_time IS NULL OR (rating_ai_response_time >= 1 AND rating_ai_response_time <= 5)),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Migration: đảm bảo bảng tbl_evaluation có các cột rating mới
    try:
        cursor.execute('PRAGMA table_info(tbl_evaluation)')
        columns = [row[1] for row in cursor.fetchall()]
        
        new_columns = [
            'rating_ai_features',
            'rating_ai_answer',
            'rating_ai_response_time'
        ]
        for column in new_columns:
            if column not in columns:
                cursor.execute(f'ALTER TABLE tbl_evaluation ADD COLUMN {column} INTEGER')
        if 'rating' in columns:
            cursor.execute('''
                UPDATE tbl_evaluation
                SET 
                    rating_ai_features = COALESCE(rating_ai_features, rating),
                    rating_ai_answer = COALESCE(rating_ai_answer, rating),
                    rating_ai_response_time = COALESCE(rating_ai_response_time, rating)
            ''')
    except sqlite3.OperationalError:
        pass  # Bảng đã đúng format hoặc chưa tồn tại
    
    # Migration: Thêm cột work_unit_id vào tbl_schedules nếu chưa có
    try:
        cursor.execute('PRAGMA table_info(tbl_schedules)')
        columns = [row[1] for row in cursor.fetchall()]
        if 'work_unit_id' not in columns:
            cursor.execute('ALTER TABLE tbl_schedules ADD COLUMN work_unit_id INTEGER')
            print("✓ Đã thêm cột work_unit_id vào tbl_schedules")
    except sqlite3.OperationalError:
        pass  # Cột đã tồn tại
    
    # Migration: Thêm cột officer_name nếu thiếu
    try:
        cursor.execute('PRAGMA table_info(tbl_schedules)')
        columns = [row[1] for row in cursor.fetchall()]
        if 'officer_name' not in columns:
            cursor.execute('ALTER TABLE tbl_schedules ADD COLUMN officer_name TEXT')
            print("✓ Đã thêm cột officer_name vào tbl_schedules")
    except sqlite3.OperationalError:
        pass
    
    # Migration: Thêm cột appointment_time nếu thiếu
    try:
        cursor.execute('PRAGMA table_info(tbl_schedules)')
        columns = [row[1] for row in cursor.fetchall()]
        if 'appointment_time' not in columns:
            cursor.execute('ALTER TABLE tbl_schedules ADD COLUMN appointment_time TEXT')
            print("✓ Đã thêm cột appointment_time vào tbl_schedules")
    except sqlite3.OperationalError:
        pass
    
    # Tạo bảng lịch sử chat
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tbl_chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tạo các VIEW tiếng Việt với JOIN bảng để hiển thị thông tin liền mạch
    # Loại bỏ id, created_at, updated_at
    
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
    conn.close()
    
    return None


def get_database_info():
    """Get database information"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    info = {
        'tables': [table['name'] for table in tables],
        'database_path': os.path.join(os.path.dirname(__file__), "coopbank.db")
    }
    
    conn.close()
    return info