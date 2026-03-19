from google import genai
from config import Config
from utils.debug_logger import log, log_function_call, log_function_result, log_api_call

class GeminiService:
    def __init__(self):
        log_function_call("GeminiService.__init__")
        self.api_keys = Config.GEMINI_API_KEYS
        self.model_name = Config.GEMINI_MODEL_NAME
        self.current_key_index = 0
        log(f"GeminiService initialized with model: {self.model_name}, {len(self.api_keys)} API keys available")
        log_function_result("GeminiService.__init__", "GeminiService instance created")
    
    def ask_question(self, question: str, context: str = "", conversation_history: str = "") -> str:
        """
        Ask question using Gemini API với SDK mới, có fallback sang nhiều keys
        
        Args:
            question: Câu hỏi
            context: Context từ template-gen
            conversation_history: Lịch sử hội thoại (nếu có)
        """
        log_function_call("GeminiService.ask_question", args=[question])
        log(f"Processing question: {question[:100]}...")
        
        # Build prompt với context và conversation history
        prompt = Config.GEMINI_PROMPT_TEMPLATE.format(
            question=question,
            context=context,
            conversation_history=conversation_history
        )
        log(f"Generated prompt length: {len(prompt)} characters")
        
        # Thử với từng API key
        last_error = None
        for attempt in range(len(self.api_keys)):
            current_key = self.api_keys[self.current_key_index]
            if not current_key:
                log(f"Skipping empty API key at index {self.current_key_index}", 'WARNING')
                self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
                continue
            
            try:
                log(f"Trying API key {self.current_key_index + 1}/{len(self.api_keys)}")
                
                # Khởi tạo client với API key hiện tại
                client = genai.Client(api_key=current_key)
                
                log_api_call("POST", f"Gemini API (model: {self.model_name})", {"contents": prompt[:200] + "..."})
                
                # Gọi API với SDK mới - truyền prompt vào contents
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=prompt  # Prompt được truyền trực tiếp vào đây
                )
                
                # Kiểm tra response
                if response and hasattr(response, 'text') and response.text:
                    answer = response.text.strip()
                    log(f"Gemini API response received, length: {len(answer)} characters")
                    
                    # Clean answer
                    answer = " ".join(answer.split())
                    log(f"Final answer processed: {answer[:100]}...")
                    log_function_result("GeminiService.ask_question", answer)
                    return answer
                else:
                    log("Gemini returned empty response", 'WARNING')
                    last_error = "Empty response from Gemini"
                    # Chuyển sang key tiếp theo
                    self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
                    continue
                    
            except Exception as e:
                error_str = str(e)
                log(f"Gemini API error with key {self.current_key_index + 1}: {error_str}", 'ERROR')
                
                # Kiểm tra nếu là lỗi RPD (Rate Per Day) hoặc rate limit
                if "429" in error_str or "rate limit" in error_str.lower() or "quota" in error_str.lower() or "RPD" in error_str:
                    log(f"RPD exhausted for key {self.current_key_index + 1}", 'WARNING')
                    last_error = f"RPD exhausted: {error_str}"
                else:
                    last_error = f"Error: {error_str}"
                
                # Chuyển sang key tiếp theo
                self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
                continue
        
        # Tất cả keys đều thất bại
        error_msg = f"Tất cả Gemini API keys đã hết RPD hoặc gặp lỗi. Lỗi cuối: {last_error}"
        log(error_msg, 'ERROR')
        log_function_result("GeminiService.ask_question", error=error_msg)
        return None  # Trả về None để báo hiệu cần fallback xuống qwen3:0.6b
