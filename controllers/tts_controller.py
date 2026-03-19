from flask import request, jsonify
from services.tts_service import TTSService
from utils.debug_logger import log, log_function_call, log_function_result, log_tts_processing

class TTSController:
    def __init__(self):
        log_function_call("TTSController.__init__")
        self.tts_service = TTSService()
        log("TTSController initialized with TTSService")
        log_function_result("TTSController.__init__", "TTSController instance created")
    
    def text_to_speech(self):
        log_function_call("TTSController.text_to_speech")
        data = request.get_json()
        text = data.get("text", "")
        log(f"TTS request for text: {text[:100]}...")
        
        try:
            log("Calling TTS service")
            audio_url = self.tts_service.text_to_speech(text)
            log(f"TTS service returned URL: {audio_url}")
            log_tts_processing(text, audio_url)
            
            response = {"url": audio_url}
            log_function_result("TTSController.text_to_speech", response)
            return jsonify(response)
        except ValueError as e:
            log(f"TTS validation error: {str(e)}", 'ERROR')
            error_response = {"error": str(e)}
            log_function_result("TTSController.text_to_speech", error=error_response)
            return jsonify(error_response), 400
        except Exception as e:
            log(f"TTS service error: {str(e)}", 'ERROR')
            error_response = {"error": f"Lỗi TTS: {str(e)}"}
            log_function_result("TTSController.text_to_speech", error=error_response)
            return jsonify(error_response), 500
