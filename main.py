from flask import Flask, jsonify, send_from_directory
from datetime import datetime
from utils.datetime_helper import get_vietnam_now
import os
import threading
from config import Config
from routes.chat_routes import chat_bp
from routes.tts_routes import tts_bp
from routes.page_routes import page_bp
from routes.schedule_routes import schedule_bp
from routes.evaluation_routes import evaluation_bp
from routes.seed_routes import seed_bp
from routes.embedding_routes import embedding_bp
from routes.work_unit_routes import work_unit_bp
from database import init_database, get_database_info
from utils.debug_logger import log, log_function_call, log_function_result


def create_app():
    log_function_call("create_app")
    
    app = Flask(__name__)
    log("Flask app created")
    
    # =========================
    #  ⚙️ CẤU HÌNH CACHE
    # =========================
    @app.after_request
    def after_request(response):
        """Tắt cache để luôn lấy dữ liệu mới"""
        log("Setting no-cache headers for response")
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

    # =========================
    #  🔧 DEBUG CONFIG
    # =========================
    @app.route('/debug-config')
    def get_debug_config():
        """Trả về thông tin debug"""
        log("Debug config requested")
        return jsonify({
            'DEBUG': Config.DEBUG,
            'timestamp': get_vietnam_now().isoformat(),
            'version': '1.0.0'
        })

    # =========================
    #  ⚙️ API CONFIG
    # =========================
    @app.route('/api/config')
    def get_config():
        """Trả về thông tin cấu hình hệ thống"""
        log("Config requested")
        return jsonify({
            'STREAMING_MODE': Config.STREAMING_MODE,
            'DEBUG': Config.DEBUG,
            'timestamp': get_vietnam_now().isoformat(),
            'version': '1.0.0'
        })

    # =========================
    #  🖼️ API SLIDESHOW ẢNH
    # =========================
    @app.route('/api/slideshow')
    def get_slideshow_images():
        """
        ✅ Trả về danh sách ảnh trong thư mục static/pictures/
        - Không cần JSON file riêng.
        - Tự động cập nhật khi thêm/xóa ảnh trong thư mục.
        """
        log("Slideshow API requested")

        pictures_dir = os.path.join(Config.STATIC_FOLDER, "pictures")

        # Nếu thư mục chưa có thì tạo
        if not os.path.exists(pictures_dir):
            os.makedirs(pictures_dir, exist_ok=True)

        # Lọc các file ảnh hợp lệ (jpg, jpeg, png, gif, webp)
        valid_exts = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.webm', '.ogg')
        image_files = sorted(
            [f for f in os.listdir(pictures_dir) if f.lower().endswith(valid_exts)]
        )

        # Tạo URL tương ứng cho mỗi ảnh
        image_urls = [f"/static/pictures/{fname}" for fname in image_files]

        log(f"Found {len(image_urls)} images for slideshow")
        return jsonify({"images": image_urls})

    # =========================
    #  🔌 ĐĂNG KÝ ROUTES
    # =========================
    log("Registering blueprints")
    app.register_blueprint(page_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(tts_bp)
    app.register_blueprint(schedule_bp)
    app.register_blueprint(evaluation_bp)
    app.register_blueprint(work_unit_bp)
    app.register_blueprint(seed_bp)
    app.register_blueprint(embedding_bp)
    log("All blueprints registered successfully")
    
    log_function_result("create_app", "Flask app created with all blueprints")
    return app


# =========================
#  ⏰ BACKGROUND SCHEDULER
# =========================
def start_export_scheduler():
    """Khởi động auto export scheduler trong background thread"""
    try:
        from database.export import start_auto_export_scheduler
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        db_file = os.path.join(current_dir, "database", "coopbank.db")
        
        log("🚀 Khởi động Auto Export Scheduler trong background thread")
        scheduler = start_auto_export_scheduler(db_file, background=True)
        if scheduler:
            log("✅ Auto Export Scheduler đã khởi động thành công")
        else:
            log("⚠️ Auto Export Scheduler không thể khởi động")
    except ImportError as e:
        log(f"⚠️ Không thể khởi động Auto Export Scheduler: {e}")
        log("💡 Chạy 'pip install APScheduler pytz' để bật tính năng auto export")
    except Exception as e:
        log(f"❌ Lỗi khi khởi động Auto Export Scheduler: {e}")


# =========================
#  🚀 CHẠY ỨNG DỤNG
# =========================
if __name__ == "__main__":
    log("Starting module_speech_v2 application")
    log(f"Debug mode: {Config.DEBUG}")
    log(f"Port: {Config.PORT}")
    
    log("Initializing database")
    db = init_database()
    log("Database initialized successfully")
    
    log(f"Creating static folder: {Config.STATIC_FOLDER}")
    os.makedirs(Config.STATIC_FOLDER, exist_ok=True)
    log("Static folder created/verified")
    
    # Tạo thư mục chứa ảnh slideshow nếu chưa có
    os.makedirs(os.path.join(Config.STATIC_FOLDER, "pictures"), exist_ok=True)
    
    # Khởi động Auto Export Scheduler trong background thread
    scheduler_thread = threading.Thread(target=start_export_scheduler, daemon=True)
    scheduler_thread.start()
    log("Auto Export Scheduler thread started (daemon mode)")
    
    log("Creating Flask application")
    app = create_app()
    
    log(f"Starting Flask server on port {Config.PORT}")
    app.run(host='0.0.0.0', debug=Config.DEBUG, port=Config.PORT, use_reloader=False)
