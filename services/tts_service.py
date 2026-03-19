import os
import hashlib
import json
from gtts import gTTS
from pydub import AudioSegment
from config import Config
from utils.debug_logger import log, log_function_call, log_function_result, log_tts_processing

class TTSService:
    def __init__(self):
        log_function_call("TTSService.__init__")
        self.audio_dir = os.path.join(Config.STATIC_FOLDER, 'audio')
        log(f"TTS audio directory: {self.audio_dir}")
        os.makedirs(self.audio_dir, exist_ok=True)
        log("TTS audio directory created/verified")
        
        # Cache để lưu trữ text -> filename mapping
        self.cache = {}
        
        # RAG audio cache path
        self.rag_audio_cache_path = "static/audio/cache/"
        self.rag_audio_mapping_path = "embeddings/audio_mapping.json"
        self.rag_audio_cache = {}
        log("TTS cache initialized")
        
        # gTTS configuration
        self.language = 'vi'  # Vietnamese
        self.slow = False  # Normal speed
        
        # Speed control with pydub
        self.speed_multiplier = 1.3  # 1.3 = nhanh 30%, 1.0 = bình thường, 0.8 = chậm 20%
        log(f"gTTS configured for Vietnamese with speed multiplier: {self.speed_multiplier}x")
        
        # Load RAG audio cache
        self._load_rag_audio_cache()
        log_function_result("TTSService.__init__", "TTSService instance created")
    
    def _load_rag_audio_cache(self):
        """Load RAG audio cache mapping"""
        try:
            if os.path.exists(self.rag_audio_mapping_path):
                with open(self.rag_audio_mapping_path, 'r', encoding='utf-8') as f:
                    self.rag_audio_cache = json.load(f)
                log(f"Loaded RAG audio cache with {len(self.rag_audio_cache)} entries")
            else:
                log("RAG audio cache not found, will create new cache")
        except Exception as e:
            log(f"Error loading RAG audio cache: {e}", 'ERROR')
            self.rag_audio_cache = {}
    
    def _get_text_hash(self, text):
        """Tạo hash từ text để làm cache key"""
        log_function_call("TTSService._get_text_hash", args=[text])
        hash_result = hashlib.md5(text.encode('utf-8')).hexdigest()
        log(f"Generated hash for text: {hash_result}")
        log_function_result("TTSService._get_text_hash", hash_result)
        return hash_result
    
    def _apply_speed_change(self, filepath):
        """Áp dụng thay đổi tốc độ sử dụng pydub"""
        try:
            if self.speed_multiplier == 1.0:
                log("Speed multiplier is 1.0, skipping speed change")
                return
            
            log(f"Applying speed change: {self.speed_multiplier}x")
            
            # Load audio file
            sound = AudioSegment.from_mp3(filepath)
            
            # Change speed
            if self.speed_multiplier != 1.0:
                sound = sound.speedup(playback_speed=self.speed_multiplier)
            
            # Export back to same file
            sound.export(filepath, format="mp3")
            
            log(f"Speed change applied successfully: {self.speed_multiplier}x")
            
        except Exception as e:
            log(f"Error applying speed change: {e}", 'WARNING')
            log("Continuing with original speed")
    
    def generate_speech(self, text):
        """Generate speech from text using gTTS with speed control"""
        log_function_call("TTSService.generate_speech", args=[text])
        log_tts_processing(text)
        
        try:
            # === KIỂM TRA RAG AUDIO CACHE TRƯỚC ===
            if text in self.rag_audio_cache:
                rag_audio_filename = self.rag_audio_cache[text]
                rag_audio_path = os.path.join(self.rag_audio_cache_path, rag_audio_filename)
                
                log(f"Found RAG audio cache: {rag_audio_filename}")
                
                # Kiểm tra file có tồn tại không
                if os.path.exists(rag_audio_path):
                    log("RAG cached file exists, returning cached URL")
                    url = f"/static/audio/cache/{rag_audio_filename}"
                    log_tts_processing(text, url)
                    log_function_result("TTSService.generate_speech", url)
                    return url
                else:
                    log("RAG cached file not found on disk, will check regular cache")
            
            # === KIỂM TRA REGULAR CACHE ===
            text_hash = self._get_text_hash(text)
            log(f"Checking regular cache for hash: {text_hash}")
            
            if text_hash in self.cache:
                cached_filename = self.cache[text_hash]
                cached_filepath = os.path.join(self.audio_dir, cached_filename)
                log(f"Found regular cached file: {cached_filename}")
                
                # Kiểm tra file có tồn tại không
                if os.path.exists(cached_filepath):
                    log("Regular cached file exists, returning cached URL")
                    url = f"/static/audio/{cached_filename}"
                    log_tts_processing(text, url)
                    log_function_result("TTSService.generate_speech", url)
                    return url
                else:
                    log("Regular cached file not found on disk, will regenerate")
            
            # === TẠO FILE MỚI NẾU KHÔNG CÓ CACHE ===
            filename = f"{text_hash}.mp3"
            filepath = os.path.join(self.audio_dir, filename)
            log(f"Generating new TTS file: {filename}")
            
            # Generate speech using gTTS
            log(f"Generating speech with gTTS (lang={self.language})")
            tts = gTTS(text=text, lang=self.language, slow=self.slow)
            
            # Save to file
            log("Saving TTS audio to file")
            tts.save(filepath)
            log(f"TTS audio saved to: {filepath}")
            
            # Apply speed change with pydub
            self._apply_speed_change(filepath)
            
            # Verify file was created
            if not os.path.exists(filepath):
                log("File was not created", 'ERROR')
                return None
            
            file_size = os.path.getsize(filepath)
            log(f"Final file size: {file_size} bytes")
            
            # Lưu vào cache
            self.cache[text_hash] = filename
            log(f"Added to cache: {text_hash} -> {filename}")
            
            # Return URL
            url = f"/static/audio/{filename}"
            log_tts_processing(text, url)
            log_function_result("TTSService.generate_speech", url)
            return url
            
        except Exception as e:
            log(f"TTS generation error: {str(e)}", 'ERROR')
            log_function_result("TTSService.generate_speech", error=str(e))
            return None
