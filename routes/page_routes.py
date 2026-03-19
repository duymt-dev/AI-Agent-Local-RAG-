from flask import Blueprint, redirect, url_for
from controllers.page_controller import PageController
from utils.debug_logger import log, log_api_call

# Tạo blueprint cho page routes
page_bp = Blueprint('pages', __name__)

# Khởi tạo controller
page_controller = PageController()

@page_bp.route("/")
def pre_start():
    log_api_call("GET", "/")
    log("Page route: / - Rendering pre-start page (idle screen)")
    return page_controller.pre_start()

@page_bp.route("/home")
def start():
    log_api_call("GET", "/home")
    log("Page route: /home - Redirecting to /voices (start_new.html)")
    # Redirect đến /voices thay vì render start.html (đã bỏ giao diện start)
    return redirect(url_for('pages.voices'))

@page_bp.route("/voices")
def voices():
    log_api_call("GET", "/voices")
    log("Page route: /voices - Rendering voices page")
    return page_controller.voices()

@page_bp.route("/schedule")
def schedule():
    log_api_call("GET", "/schedule")
    log("Page route: /schedule - Rendering schedule page")
    return page_controller.schedule()

@page_bp.route("/evaluation")
def evaluation():
    log_api_call("GET", "/evaluation")
    log("Page route: /evaluation - Rendering evaluation page")
    return page_controller.evaluation()

@page_bp.route("/information")
def information():
    log_api_call("GET", "/information")
    log("Page route: /information - Rendering information page")
    return page_controller.information()
