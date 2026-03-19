from flask import Blueprint, request
from controllers.chat_controller import ChatController
from utils.debug_logger import log, log_api_call

# Tạo blueprint cho chat routes
chat_bp = Blueprint('chat', __name__)

chat_controller = ChatController()

@chat_bp.route("/api/ask", methods=["POST"])
def ask():
    log_api_call("POST", "/api/ask", request.get_json())
    log("Chat route: /api/ask - Processing question")
    return chat_controller.ask()

@chat_bp.route("/api/chat-history", methods=["GET"])
def get_chat_history():
    log_api_call("GET", "/api/chat-history")
    log("Chat route: /api/chat-history - Retrieving chat history")
    return chat_controller.get_chat_history()

@chat_bp.route("/api/ask_stream", methods=["POST"])
def ask_stream():
    log_api_call("POST", "/api/ask_stream", request.get_json())
    log("Chat route: /api/ask_stream - Processing streaming question")
    return chat_controller.ask_stream()

@chat_bp.route("/api/clear-history", methods=["POST"])
def clear_history():
    log_api_call("POST", "/api/clear-history")
    log("Chat route: /api/clear-history - Clearing chat history")
    return chat_controller.clear_history()
