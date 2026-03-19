import uuid
from datetime import datetime
from utils.datetime_helper import get_vietnam_now_str, get_vietnam_now
from typing import List, Dict
from models.chat_history import ChatHistory
from utils.debug_logger import log, log_function_call, log_function_result, log_database_operation

class ChatService:
    def __init__(self):
        log_function_call("ChatService.__init__")
        log("ChatService initialized with database storage")
        log_function_result("ChatService.__init__", "ChatService instance created")
    
    def add_chat_entry(self, question: str, answer: str) -> Dict:
        log_function_call("ChatService.add_chat_entry", args=[question, answer])
        log(f"Adding chat entry - Question: {question[:50]}...")
        log(f"Adding chat entry - Answer: {answer[:50]}...")
        
        try:
            # Tạo và lưu vào database
            chat_history = ChatHistory(question=question, answer=answer)
            chat_history.save()
            
            log(f"Created chat entry with ID: {chat_history.id}")
            log_database_operation("INSERT", "tbl_chat_history", {"id": chat_history.id, "question": question[:50]})
            
            # Chuyển đổi sang dict để tương thích với code cũ
            chat_entry = chat_history.to_dict()
            
            log_function_result("ChatService.add_chat_entry", chat_entry)
            return chat_entry
        except Exception as e:
            log(f"Error saving chat entry to database: {e}", 'ERROR')
            # Fallback: trả về dict với uuid nếu lưu database thất bại
            chat_entry = {
                "id": str(uuid.uuid4()),
                "timestamp": get_vietnam_now().strftime("%H:%M:%S"),
                "question": question,
                "answer": answer,
                "updated_at": get_vietnam_now().isoformat()
            }
            log_function_result("ChatService.add_chat_entry", chat_entry)
            return chat_entry
    
    def get_chat_history(self, limit: int = None) -> List[Dict]:
        log_function_call("ChatService.get_chat_history")
        try:
            # Lấy từ database
            if limit:
                chat_histories = ChatHistory.get_recent(limit=limit)
            else:
                chat_histories = ChatHistory.get_all()
            
            # Chuyển đổi sang list dict
            history = [chat.to_dict() for chat in chat_histories]
            
            log(f"Retrieving chat history with {len(history)} entries from database")
            log_function_result("ChatService.get_chat_history", f"Returning {len(history)} entries")
            return history
        except Exception as e:
            log(f"Error retrieving chat history from database: {e}", 'ERROR')
            log_function_result("ChatService.get_chat_history", "Error retrieving history")
            return []
    
    def clear_chat_history(self) -> None:
        log_function_call("ChatService.clear_chat_history")
        log("Chat history clear requested - database preserved (storage only)")
        log_function_result("ChatService.clear_chat_history", "Database preserved, only frontend cache cleared")
