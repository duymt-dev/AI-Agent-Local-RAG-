from flask import Blueprint, request, jsonify
from services.tts_service import TTSService
from utils.debug_logger import log, log_api_call, log_tts_processing

tts_bp = Blueprint('tts', __name__)

# Create global TTS service instance for cache
tts_service = TTSService()

@tts_bp.route('/api/tts', methods=['POST'])
def generate_tts():
    log_api_call("POST", "/api/tts", request.get_json())
    log("TTS route: /api/tts - Processing TTS request")
    
    try:
        data = request.get_json()
        text = data.get('text', '')
        log(f"TTS request text: {text[:100]}...")
        
        if not text:
            log("TTS request failed: No text provided", 'ERROR')
            return jsonify({'error': 'No text provided'}), 400
        
        log("Starting TTS generation process")
        # pyttsx3 is synchronous, no need for async
        audio_url = tts_service.generate_speech(text)
        
        if audio_url:
            log(f"TTS generation successful: {audio_url}")
            log_tts_processing(text, audio_url)
            return jsonify({'url': audio_url})
        else:
            log("TTS generation failed: No audio URL returned", 'ERROR')
            return jsonify({'error': 'Failed to generate speech'}), 500
        
    except Exception as e:
        log(f"TTS route error: {str(e)}", 'ERROR')
        return jsonify({'error': str(e)}), 500
