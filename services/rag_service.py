import os
import torch
import time
import difflib
import hashlib
import json
import re
import uuid
from collections import defaultdict, deque
from typing import Dict, List, Generator
from langchain_ollama import OllamaLLM
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings
from langchain_core.callbacks import StreamingStdOutCallbackHandler
from config import Config
from utils.debug_logger import log, log_function_call, log_function_result, log_voice_processing
from embeddings.embedding_chroma import load_chroma_vector_store, search_chroma_cosine
from services.synonym_dict import SYNONYM_DICTIONARY

# Singleton instance
_rag_service_instance = None

def get_rag_service():
    """Get singleton RAGService instance"""
    global _rag_service_instance
    if _rag_service_instance is None:
        _rag_service_instance = RAGService()
    return _rag_service_instance

def reload_rag_service():
    """Reload collections in singleton RAGService instance"""
    global _rag_service_instance
    if _rag_service_instance is not None:
        _rag_service_instance.reload_collections()
    else:
        # Nếu chưa có instance, tạo mới
        _rag_service_instance = RAGService()

TTS_ABBREVIATION_PATTERNS = [
    (re.compile(r"\bQTDND\b", re.IGNORECASE), "Quỹ tín dụng nhân dân"),
    (re.compile(r"\bNHNN\b", re.IGNORECASE), "Ngân hàng Nhà nước"),
    (re.compile(r"\bTCTD\b", re.IGNORECASE), "tổ chức tín dụng"),
    (re.compile(r"\bCF[\-\s]?eBank\b", re.IGNORECASE), "CF eBank"),
    (re.compile(r"\bDN\b", re.IGNORECASE), "doanh nghiệp"),
    (re.compile(r"\bCN\b", re.IGNORECASE), "chi nhánh"),
]

BULLET_CHAR_PATTERN = re.compile(r"[•·▪●►]+")
SYMBOL_STRIP_PATTERN = re.compile(r"[`~^_*<>\[\]\{\}\\|]+")


def normalize_answer_for_tts(answer: str) -> str:
    """
    Chuẩn hóa câu trả lời trước khi chuyển sang TTS:
    - Mở rộng các từ viết tắt phổ biến.
    - Loại bỏ/ký hiệu đặc biệt gây lỗi phát âm.
    - Gom khoảng trắng.
    """
    if not answer:
        return ""

    # Thay thế ký tự đặc biệt bằng từ tương ứng
    normalized = answer.replace("&", " và ")
    normalized = normalized.replace("/", " trên ")
    
    # Xóa các ký tự không cần thiết
    normalized = normalized.replace("*", "")
    normalized = normalized.replace('"', "")
    normalized = normalized.replace("'", "")
    
    # Mở rộng từ viết tắt
    for pattern, replacement in TTS_ABBREVIATION_PATTERNS:
        normalized = pattern.sub(replacement, normalized)

    # Loại bỏ bullet và symbol đặc biệt
    normalized = BULLET_CHAR_PATTERN.sub(", ", normalized)
    normalized = SYMBOL_STRIP_PATTERN.sub(" ", normalized)
    
    # Gom khoảng trắng
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


class RAGService:
    def __init__(self):
        log_function_call("RAGService.__init__")
        self.embedding_model = None
        self.generation_model = None
        self.qa_collection = None
        self.gen_collection = None
        self.audio_cache = {}  # Cache cho audio files
        self.audio_cache_path = "static/audio/cache/"
        self.audio_mapping_path = "embeddings/audio_mapping.json"
        self.audio_mapping_path_gen = "embeddings/audio_mapping_gen.json"
        self.conversation_history = defaultdict(lambda: deque(maxlen=6))
        self.special_responses = {
            # Lời chào mở đầu
            "xin chào": "Ngân hàng Hợp tác xã Việt Nam xin kính chào. Tôi là Bambo, Lễ tân thông minh. Tôi có thể giúp gì cho Quý khách ạ?",
            "chào bạn": "Ngân hàng Hợp tác xã Việt Nam xin kính chào. Tôi là Bambo, Lễ tân thông minh. Tôi có thể giúp gì cho Quý khách ạ?",
            "chào bambo": "Ngân hàng Hợp tác xã Việt Nam xin kính chào. Tôi là Bambo, Lễ tân thông minh. Tôi có thể giúp gì cho Quý khách ạ?",
            "hello": "Ngân hàng Hợp tác xã Việt Nam xin kính chào. Tôi là Bambo, Lễ tân thông minh. Tôi có thể giúp gì cho Quý khách ạ?",

            # Lời chào kết thúc
            "tạm biệt": "Rất vui được hỗ trợ Quý khách. Hẹn gặp lại!",
            "chào tạm biệt": "Rất vui được hỗ trợ Quý khách. Hẹn gặp lại!",
            "bye": "Rất vui được hỗ trợ Quý khách. Hẹn gặp lại!",
            "goodbye": "Rất vui được hỗ trợ Quý khách. Hẹn gặp lại!",
            "hẹn gặp lại": "Rất vui được hỗ trợ Quý khách. Hẹn gặp lại Quý khách sớm ạ!",

            # Lời cảm ơn hoặc khen
            "cám ơn": "Rất hân hạnh được phục vụ Quý khách. Quý khách cần thêm hỗ trợ gì xin cứ nói ạ.",
            "cảm ơn": "Rất hân hạnh được phục vụ Quý khách. Quý khách cần thêm hỗ trợ gì xin cứ nói ạ.",
            "thank you": "Rất hân hạnh được phục vụ Quý khách. Quý khách cần thêm hỗ trợ gì xin cứ nói ạ.",
            "thanks": "Rất hân hạnh được phục vụ Quý khách. Quý khách cần thêm hỗ trợ gì xin cứ nói ạ.",

            # Hỏi về vai trò/nhiệm vụ
            "bạn là ai": "Tôi là Bambo, robot lễ tân của Co-opBank. Tôi có thể giúp Quý khách tra cứu thông tin sản phẩm, chỉ dẫn, đặt lịch hẹn và nhiều hơn thế nữa. Quý khách cần hỗ trợ gì ạ?",
            "bạn làm gì": "Tôi là Bambo, robot lễ tân của Co-opBank. Tôi có thể giúp Quý khách tra cứu thông tin sản phẩm, chỉ dẫn, đặt lịch hẹn và nhiều hơn thế nữa. Quý khách cần hỗ trợ gì ạ?",
            "nhiệm vụ của bạn": "Tôi là Bambo, robot lễ tân của Co-opBank. Tôi có thể giúp Quý khách tra cứu thông tin sản phẩm, chỉ dẫn, đặt lịch hẹn và nhiều hơn thế nữa. Quý khách cần hỗ trợ gì ạ?",
            "bạn giúp được gì": "Tôi là Bambo, robot lễ tân của Co-opBank. Tôi có thể giúp Quý khách tra cứu thông tin sản phẩm, chỉ dẫn, đặt lịch hẹn và nhiều hơn thế nữa. Quý khách cần hỗ trợ gì ạ?",
        }
        log("RAGService initializing models")
        self._initialize_models()
        log_function_result("RAGService.__init__", "RAGService instance created")

    def _check_special_response(self, question: str):
        """Kiểm tra và trả về phản hồi đặc biệt (chào hỏi, cảm ơn, tạm biệt, giới thiệu)."""
        if not question:
            return None
        normalized_question = question.lower().strip()
        for keyword, reply in self.special_responses.items():
            if keyword in normalized_question:
                log(f"Matched special response keyword '{keyword}'")
                return reply
        return None

    def _normalize_session_id(self, session_id: str) -> str:
        """
        Chuẩn hóa session_id để đảm bảo luôn có giá trị.
        Nếu không có session_id, tạo mới để tránh rò rỉ context giữa các người dùng.
        
        Args:
            session_id: Session ID từ client (có thể None hoặc rỗng)
            
        Returns:
            Session ID đã được chuẩn hóa (luôn có giá trị)
        """
        if not session_id or not session_id.strip():
            # Tạo session_id mới thay vì dùng chung "default_session"
            # để tránh rò rỉ context giữa các người dùng khác nhau
            new_session_id = str(uuid.uuid4())
            log(f"Warning: No session_id provided, created new unique session: {new_session_id}", "WARNING")
            log("Note: Frontend should always provide a unique session_id for each user/device", "WARNING")
            return new_session_id
        return session_id.strip()

    def _append_history(self, session_id: str, role: str, content: str):
        """Lưu câu hỏi/câu trả lời vào lịch sử hội thoại."""
        if not content:
            return
        normalized_id = self._normalize_session_id(session_id)
        sanitized_content = content.strip()
        if not sanitized_content:
            return
        self.conversation_history[normalized_id].append({
            "role": role,
            "content": sanitized_content
        })

    def _build_conversation_block(self, session_id: str, max_turns: int = 3) -> str:
        """Tạo block lịch sử hội thoại gần nhất để đưa vào prompt."""
        normalized_id = self._normalize_session_id(session_id)
        history = self.conversation_history.get(normalized_id)
        if not history:
            return ""
        recent = list(history)[-max_turns * 2:]
        if not recent:
            return ""
        lines = []
        for item in recent:
            role_label = "Khách" if item["role"] == "user" else "Bambo"
            lines.append(f"{role_label}: {item['content']}")
        return "LỊCH SỬ HỘI THOẠI GẦN ĐÂY:\n" + "\n".join(lines) + "\n"

    def _apply_synonym_dictionary(self, question: str) -> str:
        """
        Áp dụng dictionary đồng nghĩa để thay thế từ khẩu ngữ bằng từ trong tài liệu.
        
        Args:
            question: Câu hỏi gốc
            
        Returns:
            Câu hỏi đã được thay thế đồng nghĩa
        """
        if not question:
            return question
        
        result = question
        original = question
        
        # Sắp xếp theo độ dài (dài trước) để ưu tiên cụm từ
        sorted_synonyms = sorted(
            SYNONYM_DICTIONARY.items(), 
            key=lambda x: len(x[0]), 
            reverse=True
        )
        
        # Thay thế từng từ đồng nghĩa (case-insensitive)
        for synonym, standard_term in sorted_synonyms:
            # Dùng word boundary để tránh thay thế nhầm (ví dụ: "hotline" trong "hotline123")
            pattern = r'\b' + re.escape(synonym) + r'\b'
            result = re.sub(pattern, standard_term, result, flags=re.IGNORECASE)
        
        # Log nếu có thay đổi
        if result != original:
            log(f"Synonym applied: '{original}' -> '{result}'")
        
        return result

    def _rewrite_query_with_gemini(self, question: str) -> str:
        """Dùng Gemini để viết lại câu hỏi thành truy vấn phù hợp với tài liệu."""
        if not question:
            return question
        try:
            from services.gemini_service import GeminiService
            gemini_service = GeminiService()

            prompt = f"""
Bạn là trợ lý cho hệ thống tìm kiếm tài liệu ngân hàng hợp tác xã Việt Nam (Co-opBank).
Nhiệm vụ của bạn: VIẾT LẠI câu hỏi dưới dạng TRUY VẤN TÌM KIẾM NGẮN GỌN,
dùng từ ngữ tiếng Việt chuẩn, trung tính, mang tính "tài liệu".

YÊU CẦU:
- Giữ nguyên ý nghĩa câu hỏi.
- Rút gọn thành từ khóa chính, dùng từ tiếng Việt chuẩn.
- Ví dụ: "hotline của ngân hàng là gì?" → "số điện thoại" hoặc "hotline" (tùy vào từ nào phù hợp)
- Chỉ trả về DUY NHẤT câu truy vấn đã được viết lại.
- Không giải thích gì thêm, không thêm tiền tố kiểu "Câu hỏi đã viết lại:".

CÂU HỎI GỐC:
{question}
"""
            rewritten = gemini_service.ask_question(
                question=prompt,
                context="",
                conversation_history=""
            )
            if rewritten:
                rewritten_clean = rewritten.strip()
                # nếu Gemini trả về nhiều dòng, lấy dòng đầu
                first_line = rewritten_clean.split("\n")[0].strip()
                # fallback: nếu quá ngắn hoặc rỗng thì dùng lại question gốc
                if len(first_line) > 3:
                    log(f"Query rewritten by Gemini: '{question}' -> '{first_line}'")
                    return first_line
        except Exception as e:
            log(f"Gemini query rewrite failed: {e}", "WARNING")
        return question
        
    def _initialize_models(self):
        """Initialize embedding and generation models"""
        try:
            # Set torch threads for better performance. If already set earlier in
            # the process, silently ignore to avoid RuntimeError from PyTorch.
            try:
                torch.set_num_threads(max(1, os.cpu_count() or 1))
                torch.set_num_interop_threads(1)
            except Exception:
                pass
            
            # Load embedding model
            self.embedding_model = HuggingFaceEmbeddings(
                model_name="BAAI/bge-m3", 
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True}, 
                show_progress=True
            )
            
            # Load generation model
            self.generation_model = OllamaLLM(
                model="qwen3:0.6b",
                base_url="http://ollama:11434",
                temperature=0.7,
                num_predict=1024,
                top_p=0.7,
                callbacks=[StreamingStdOutCallbackHandler()]
            )
            
            # Load ChromaDB vector store
            vector_store_path = "embeddings/chroma_db"
            if os.path.exists(vector_store_path):
                # Load template-qa collection
                self.qa_collection = load_chroma_vector_store(
                    self.embedding_model, 
                    vector_store_path, 
                    collection_name="template-qa"
                )
                
                # Load template-gen collection
                self.gen_collection = load_chroma_vector_store(
                    self.embedding_model, 
                    vector_store_path, 
                    collection_name="template-gen"
                )
                
                log(f"ChromaDB collections loaded - QA: {self.qa_collection is not None}, GEN: {self.gen_collection is not None}")
                
                # Tạo audio cache cho template-qa
                if self.qa_collection:
                    self._create_audio_cache()
            else:
                self.qa_collection = None
                self.gen_collection = None
                log("ChromaDB path not found", 'WARNING')
                
        except Exception as e:
            log(f"Error initializing models: {e}", 'ERROR')
            self.qa_collection = None
            self.gen_collection = None
    
    def reload_collections(self):
        """Reload ChromaDB collections sau khi rebuild (không reload models)"""
        log_function_call("RAGService.reload_collections")
        try:
            vector_store_path = "embeddings/chroma_db"
            if os.path.exists(vector_store_path):
                # Reload template-qa collection
                self.qa_collection = load_chroma_vector_store(
                    self.embedding_model, 
                    vector_store_path, 
                    collection_name="template-qa"
                )
                
                # Reload template-gen collection
                self.gen_collection = load_chroma_vector_store(
                    self.embedding_model, 
                    vector_store_path, 
                    collection_name="template-gen"
                )
                
                log(f"ChromaDB collections reloaded - QA: {self.qa_collection is not None}, GEN: {self.gen_collection is not None}")
                
                # Recreate audio cache cho template-qa
                if self.qa_collection:
                    self._create_audio_cache()
                    
                log_function_result("RAGService.reload_collections", "Collections reloaded successfully")
            else:
                self.qa_collection = None
                self.gen_collection = None
                log("ChromaDB path not found", 'WARNING')
                log_function_result("RAGService.reload_collections", "ChromaDB path not found")
        except Exception as e:
            log(f"Error reloading collections: {e}", 'ERROR')
            self.qa_collection = None
            self.gen_collection = None
            log_function_result("RAGService.reload_collections", f"Error: {e}")
    
    def _create_audio_cache(self):
        """Tạo audio cache cho tất cả đáp án trong template-qa"""
        try:
            log("Creating audio cache for template-qa collection")
            
            # Tạo thư mục cache nếu chưa có
            os.makedirs(self.audio_cache_path, exist_ok=True)
            
            # Load audio mapping nếu có
            if os.path.exists(self.audio_mapping_path):
                with open(self.audio_mapping_path, 'r', encoding='utf-8') as f:
                    self.audio_cache = json.load(f)
                log(f"Loaded audio cache with {len(self.audio_cache)} entries")
                return
            
            # Lấy tất cả documents từ template-qa
            all_data = self.qa_collection.get()
            documents = all_data.get('documents', [])
            
            log(f"Processing {len(documents)} QA documents for audio cache")
            
            for i, doc in enumerate(documents):
                # Trích xuất đáp án từ mỗi document
                answer = ""
                if "A :" in doc:
                    answer = doc.split("A :")[1].strip()
                elif "A:" in doc:
                    answer = doc.split("A:")[1].strip()
                
                if not answer:
                    continue
                
                # Tạo hash cho đáp án để làm tên file
                answer_hash = hashlib.md5(answer.encode('utf-8')).hexdigest()[:12]
                audio_filename = f"qa_{answer_hash}.mp3"
                audio_path = os.path.join(self.audio_cache_path, audio_filename)
                
                # Nếu file chưa tồn tại, tạo mới
                if not os.path.exists(audio_path):
                    log(f"Creating audio for answer {i+1}/{len(documents)}: {answer[:50]}...")
                    # Tạo audio từ đáp án (placeholder - cần implement TTS)
                    self._generate_audio(answer, audio_path)
                else:
                    log(f"Audio already exists for answer {i+1}: {audio_filename}")
                
                # Lưu mapping
                self.audio_cache[answer] = audio_filename
            
            # Lưu audio mapping
            with open(self.audio_mapping_path, 'w', encoding='utf-8') as f:
                json.dump(self.audio_cache, f, ensure_ascii=False, indent=2)
            
            log(f"Created audio cache for {len(self.audio_cache)} QA answers")
            
        except Exception as e:
            log(f"Error creating audio cache: {e}", 'ERROR')

    def create_audio_cache_for_gen(self, max_items: int = 50, max_chars: int = 220) -> int:
        """Tạo audio cache cho template-gen (tóm tắt ngắn mỗi chunk để phát).
        Lưu mapping tại embeddings/audio_mapping_gen.json. Trả về số audio đã tạo.
        """
        try:
            if not self.gen_collection:
                return 0

            os.makedirs(self.audio_cache_path, exist_ok=True)

            # Load mapping gen nếu có
            gen_mapping = {}
            if os.path.exists(self.audio_mapping_path_gen):
                try:
                    with open(self.audio_mapping_path_gen, 'r', encoding='utf-8') as f:
                        gen_mapping = json.load(f)
                except Exception:
                    gen_mapping = {}

            # Lấy documents từ template-gen (có thể rất nhiều → giới hạn)
            all_data = self.gen_collection.get()
            documents = all_data.get('documents', [])
            count_created = 0

            for i, doc in enumerate(documents):
                if count_created >= max_items:
                    break

                text = (doc or '').strip()
                if not text:
                    continue

                # Rút gọn để phát, ưu tiên câu đầu/đoạn đầu
                short_text = text.split('\n')[0].strip()
                if len(short_text) < 30:
                    # nếu câu đầu quá ngắn, lấy tiếp phần đầu văn bản
                    short_text = text[:max_chars].strip()
                else:
                    short_text = short_text[:max_chars].strip()

                if not short_text:
                    continue

                # Tạo tên file từ hash
                text_hash = hashlib.md5(short_text.encode('utf-8')).hexdigest()[:12]
                audio_filename = f"gen_{text_hash}.mp3"
                audio_path = os.path.join(self.audio_cache_path, audio_filename)

                if not os.path.exists(audio_path):
                    log(f"Creating GEN audio {count_created+1}/{max_items}: {short_text[:50]}...")
                    self._generate_audio(short_text, audio_path)
                else:
                    log(f"GEN audio exists: {audio_filename}")

                gen_mapping[short_text] = audio_filename
                count_created += 1

            # Lưu mapping gen
            with open(self.audio_mapping_path_gen, 'w', encoding='utf-8') as f:
                json.dump(gen_mapping, f, ensure_ascii=False, indent=2)

            log(f"Created GEN audio cache for {count_created} chunks (limit {max_items})")
            return count_created

        except Exception as e:
            log(f"Error creating GEN audio cache: {e}", 'ERROR')
            return 0
    
    def _generate_audio(self, text: str, output_path: str):
        """Tạo audio từ text sử dụng gTTS với speed control"""
        try:
            log(f"Generating audio for: {text[:50]}...")
            
            # Import gTTS và pydub
            from gtts import gTTS
            from pydub import AudioSegment
            
            # Generate audio file với gTTS
            tts = gTTS(text=text, lang='vi', slow=False)
            tts.save(output_path)
            
            log(f"Audio generated, applying speed change...")
            
            # Áp dụng tăng tốc độ
            sound = AudioSegment.from_mp3(output_path)
            faster_sound = sound.speedup(playback_speed=1.3)  # Nhanh 30%
            faster_sound.export(output_path, format="mp3")
            
            log(f"Audio generated successfully with speed 1.3x: {output_path}")
            
        except Exception as e:
            log(f"Error generating audio: {e}", 'ERROR')
            # Fallback: tạo placeholder file
            try:
                with open(output_path, 'w') as f:
                    f.write(f"# Audio placeholder for: {text}")
                log(f"Created placeholder audio: {output_path}")
            except Exception as fallback_error:
                log(f"Error creating placeholder: {fallback_error}", 'ERROR')
    
    def _get_audio_file(self, answer: str) -> str:
        """Lấy audio file cho đáp án"""
        audio_filename = self.audio_cache.get(answer)
        if audio_filename:
            return os.path.join(self.audio_cache_path, audio_filename)
        return None
    
    def ask_question(self, question: str, session_id: str = None) -> Dict[str, str]:
        """Ask a question using RAG system and return answer with redirect"""
        log_function_call("RAGService.ask_question", args=[question])
        log_voice_processing("question_received", f"Question: {question[:100]}...")
        normalized_session_id = self._normalize_session_id(session_id)
        conversation_block = self._build_conversation_block(normalized_session_id)
        conversation_section = f"{conversation_block}\n" if conversation_block else ""
        self._append_history(normalized_session_id, "user", question)

        # Kiểm tra câu trả lời đặc biệt trước khi xử lý (dùng câu hỏi gốc)
        special_reply = self._check_special_response(question)
        if special_reply:
            log("Returning special response without querying RAG collections")
            log_function_result("RAGService.ask_question", special_reply)
            self._append_history(normalized_session_id, "assistant", special_reply)
            return {"answer": special_reply, "redirect": None}

        # BƯỚC 1: Xử lý đồng nghĩa bằng dictionary (nhanh, chính xác)
        question = self._apply_synonym_dictionary(question)
        log(f"After synonym processing: {question}")
        
        if not self.qa_collection or not self.gen_collection:
            log("RAG system not initialized", 'ERROR')
            error_msg = "Xin lỗi, hệ thống RAG chưa được khởi tạo. Vui lòng kiểm tra vector store và Ollama service."
            log_function_result("RAGService.ask_question", error=error_msg)
            return {"answer": error_msg, "redirect": None}
        
        try:
            log("RAG system is available, processing question")
            
            # === TẦNG 1: Tìm kiếm trong template-qa (với câu hỏi sau synonym, chưa rewrite) ===
            log("Step 1: Searching in template-qa collection with synonym-processed question (no rewrite)")
            qa_results = search_chroma_cosine(
                self.qa_collection,
                question,  # Dùng câu hỏi sau synonym, chưa rewrite
                self.embedding_model,
                k=5, 
                threshold=0.65  # Sử dụng threshold 0.65 như yêu cầu
            )
            log(f"Template-qa search result: {len(qa_results) if qa_results else 0} results found")
            
            # Nếu không tìm thấy kết quả trong template-qa, mới thực hiện rewrite
            if not qa_results:
                log("No results found in template-qa, applying Gemini rewrite and searching again")
                # BƯỚC 2: Dùng Gemini để rewrite câu hỏi thành truy vấn tìm kiếm
                processed_question = self._rewrite_query_with_gemini(question)
                log(f"Processed query after rewrite: {processed_question}")
                
                # Tìm lại trong template-qa với câu hỏi đã rewrite
                qa_results = search_chroma_cosine(
                    self.qa_collection,
                    processed_question,
                    self.embedding_model,
                    k=5, 
                    threshold=0.65
                )
                log(f"Template-qa search after rewrite: {len(qa_results) if qa_results else 0} results found")
            else:
                # Nếu đã có kết quả, không cần rewrite
                processed_question = question  # Giữ nguyên câu hỏi sau synonym
                log("Found results in template-qa without rewrite, skipping rewrite step")
            
            # Nếu có kết quả trong template-qa
            if qa_results:
                best_qa_result = qa_results[0]  # Lấy kết quả tốt nhất
                log(f"Found QA result with similarity: {best_qa_result['cosine_similarity']:.4f}")
                log(f"Total QA results found: {len(qa_results)}")
                
                # Trích xuất đáp án trực tiếp từ A: hoặc A :
                doc_content = best_qa_result['document']
                answer = ""
                
                if "A :" in doc_content:
                    answer = doc_content.split("A :")[1].strip()
                elif "A:" in doc_content:
                    answer = doc_content.split("A:")[1].strip()
                
                if answer:
                    # Lấy redirect từ metadata
                    redirect = best_qa_result['metadata'].get('redirect')
                    
                    # Lấy audio file từ cache
                    audio_file = self._get_audio_file(answer)
                    
                    log(f"Direct answer from QA: {answer[:100]}...")
                    log(f"Redirect: {redirect}")
                    log(f"Audio file: {audio_file}")
                    
                    refined_answer = answer
                    try:
                        log("Enhancing QA answer using Gemini 2.5 Flash-Lite")
                        from services.gemini_service import GeminiService
                        gemini_service = GeminiService()
                        gemini_answer = gemini_service.ask_question(
                            question=question,
                            context=doc_content,
                            conversation_history=conversation_section
                        )
                        if gemini_answer:
                            refined = gemini_answer.strip()
                            refined = re.sub(r'^(bambo|trợ lý)\s*[:\-]\s*', '', refined, flags=re.IGNORECASE)
                            if refined:
                                refined = normalize_answer_for_tts(refined)  # Normalize để xử lý từ viết tắt, dấu câu, ký tự đặc biệt
                                refined_answer = refined
                                log("Gemini provided refined answer for QA result")
                    except Exception as gemini_error:
                        log(f"Gemini enhancement failed: {gemini_error}", 'WARNING')
                    
                    log_voice_processing("answer_generated", f"Answer: {refined_answer[:100]}...")
                    log_function_result("RAGService.ask_question", refined_answer)
                    self._append_history(normalized_session_id, "assistant", refined_answer)
                    
                    return {
                        "answer": refined_answer,
                        "redirect": redirect,
                        "audio_file": audio_file  # Thêm audio file vào response
                    }
            
            # === TẦNG 2: Fallback sang template-gen ===
            log("No QA results found, searching in template-gen collection")
            GEN_SEARCH_TOP_K = 10
            GEN_BASE_THRESHOLD = 0.4
            GEN_MIN_THRESHOLD = 0.25
            GEN_KEEP_TOP_N = 2
            
            raw_gen_results = search_chroma_cosine(
                self.gen_collection,
                processed_question,
                self.embedding_model,
                k=GEN_SEARCH_TOP_K,
                threshold=GEN_MIN_THRESHOLD
            )
            
            gen_results = []
            if not raw_gen_results:
                log("Template-gen search returned 0 chunks above minimum threshold", "WARNING")
            else:
                top_similarity = raw_gen_results[0].get('cosine_similarity', 0.0)
                adaptive_threshold = GEN_BASE_THRESHOLD
                if top_similarity < GEN_BASE_THRESHOLD:
                    adaptive_threshold = max(GEN_MIN_THRESHOLD, top_similarity - 0.05)
                log(f"Template-gen search stats: top_similarity={top_similarity:.4f}, "
                    f"adaptive_threshold={adaptive_threshold:.4f}, total_chunks={len(raw_gen_results)}")
                
                for result in raw_gen_results:
                    sim = result.get('cosine_similarity', 0.0)
                    if sim >= adaptive_threshold:
                        gen_results.append(result)
                
                if not gen_results:
                    keep_n = min(GEN_KEEP_TOP_N, len(raw_gen_results))
                    gen_results = raw_gen_results[:keep_n]
                    log(f"No chunk met adaptive threshold. Keeping top {keep_n} chunks "
                        f"(top similarity: {top_similarity:.4f})", "WARNING")
            
            # if not gen_results:
            #     log("No relevant documents found in both collections", 'WARNING')
            #     no_info_msg = "Hiện tại chưa có thông tin về vấn đề này. Xin quý khách vui lòng đến trực tiếp quầy giao dịch để được hỗ trợ thêm ạ."
            #     log_function_result("RAGService.ask_question", no_info_msg)
            #     return {"answer": no_info_msg, "redirect": None}
            
            # Tối ưu context: ưu tiên full_section, xử lý overlap, sắp xếp, giới hạn độ dài
            MAX_CONTEXT_LENGTH = 2000  # Giới hạn ~2000 ký tự
            MAX_CONTEXT_CHUNKS = 4     # Chỉ lấy top 3 chunks như comment
            
            # Log tất cả chunks từ search results để verify embedding
            log("=" * 80)
            log("ALL CHUNKS FROM SEARCH RESULTS:")
            for idx, result in enumerate(gen_results):
                doc = result.get('document', '')
                metadata = result.get('metadata', {})
                similarity = result.get('cosine_similarity', 0.0)
                chunk_type = metadata.get('chunk_type', 'unknown')
                section_title = metadata.get('section_title', 'N/A')
                section_id = metadata.get('section_id', 'N/A')
                part_num = metadata.get('part_num', 'N/A')
                
                log(f"\n--- Chunk {idx+1}/{len(gen_results)} ---")
                log(f"  Type: {chunk_type}")
                log(f"  Section Title: {section_title}")
                log(f"  Section ID: {section_id}, Part Num: {part_num}")
                log(f"  Similarity: {similarity:.4f}")
                log(f"  Length: {len(doc)} chars")
                log(f"  Source: {metadata.get('source', 'N/A')}")
                log(f"  Content (first 300 chars): {doc[:300]}...")
                if len(doc) > 300:
                    log(f"  Content (last 100 chars): ...{doc[-100:]}")
            log("=" * 80)
            
            # Phân loại chunks theo chunk_type
            full_section_chunks = []
            section_part_chunks = []
            character_based_chunks = []
            
            for result in gen_results:
                metadata = result.get('metadata', {})
                chunk_type = metadata.get('chunk_type', 'character_based')
                
                if chunk_type == 'full_section':
                    full_section_chunks.append(result)
                elif chunk_type == 'section_part':
                    section_part_chunks.append(result)
                else:
                    character_based_chunks.append(result)
            
            # Log summary theo loại
            log(f"Summary: {len(full_section_chunks)} full_section, "
                f"{len(section_part_chunks)} section_part, "
                f"{len(character_based_chunks)} character_based")
            
            # Sắp xếp tất cả chunks theo similarity, ưu tiên full_section khi cùng similarity
            def similarity_sort_key(result):
                similarity = result.get('cosine_similarity', 0.0)
                chunk_type = result.get('metadata', {}).get('chunk_type', '')
                # Ưu tiên full_section: thêm 0.1 vào similarity để nó được ưu tiên hơn khi similarity gần bằng
                # Sử dụng negative để sort descending (cao nhất trước)
                priority_boost = 0.1 if chunk_type == 'full_section' else (0.05 if chunk_type == 'section_part' else 0.0)
                return -(similarity + priority_boost)
            
            # Gộp tất cả chunks và sắp xếp theo similarity (cao nhất trước)
            all_chunks = full_section_chunks + section_part_chunks + character_based_chunks
            all_chunks.sort(key=similarity_sort_key)
            
            # Lấy top MAX_CONTEXT_CHUNKS chunks
            selected_chunks = all_chunks[:MAX_CONTEXT_CHUNKS]
            
            # Log số lượng từng loại đã chọn
            selected_full = sum(1 for c in selected_chunks if c.get('metadata', {}).get('chunk_type') == 'full_section')
            selected_part = sum(1 for c in selected_chunks if c.get('metadata', {}).get('chunk_type') == 'section_part')
            selected_char = sum(1 for c in selected_chunks if c.get('metadata', {}).get('chunk_type') == 'character_based')
            log(f"Selected {len(selected_chunks)} chunks: {selected_full} full_section, {selected_part} section_part, {selected_char} character_based")
            
            # Sắp xếp chunks: theo file_path, section_id, part_num
            def sort_key(result):
                metadata = result.get('metadata', {})
                file_path = metadata.get('file_path', '')
                section_id = metadata.get('section_id', -1)
                part_num = metadata.get('part_num', -1)
                chunk_type = metadata.get('chunk_type', '')
                # Ưu tiên full_section, sau đó section_part, cuối cùng character_based
                type_priority = {'full_section': 0, 'section_part': 1, 'character_based': 2}
                return (type_priority.get(chunk_type, 3), file_path, section_id, part_num)
            
            selected_chunks.sort(key=sort_key)
            
            # Xử lý overlap và tạo context
            context_parts = []
            total_length = 0
            
            for i, result in enumerate(selected_chunks[:MAX_CONTEXT_CHUNKS]):
                doc = result['document']
                metadata = result.get('metadata', {})
                chunk_type = metadata.get('chunk_type', '')
                section_id = metadata.get('section_id', -1)
                part_num = metadata.get('part_num', -1)
                file_path = metadata.get('file_path', 'unknown')
                
                # Xử lý overlap: chỉ cho section_part chunks liên tiếp từ cùng section
                if chunk_type == 'section_part' and i > 0:
                    prev_result = selected_chunks[i - 1]
                    prev_metadata = prev_result.get('metadata', {})
                    prev_section_id = prev_metadata.get('section_id', -1)
                    prev_part_num = prev_metadata.get('part_num', -1)
                    prev_chunk_type = prev_metadata.get('chunk_type', '')
                    prev_doc = prev_result['document']
                    
                    # Nếu cùng section và chunks liên tiếp (part_num cách nhau 1)
                    if (section_id == prev_section_id and 
                        prev_chunk_type == 'section_part' and
                        part_num == prev_part_num + 1):
                        
                        # Tìm và loại bỏ overlap (100 ký tự)
                        overlap_size = 100
                        overlap_found = 0
                        
                        for j in range(min(overlap_size, len(prev_doc), len(doc)), 0, -1):
                            if prev_doc[-j:] == doc[:j]:
                                overlap_found = j
                                break
                        
                        if overlap_found > 0:
                            doc = doc[overlap_found:].lstrip()
                            log(f"Removed {overlap_found} chars overlap between section {section_id} parts {prev_part_num} and {part_num}")
                
                # Kiểm tra độ dài context
                doc_length = len(doc)
                if total_length + doc_length > MAX_CONTEXT_LENGTH:
                    remaining = MAX_CONTEXT_LENGTH - total_length
                    if remaining > 100:  # Chỉ thêm nếu còn đủ chỗ
                        # Cắt ở câu gần nhất
                        truncated = doc[:remaining].rsplit('.', 1)[0] + '.'
                        context_parts.append(truncated)
                        log(f"Truncated chunk to fit context limit")
                    break
                
                context_parts.append(doc)
                total_length += doc_length
                
                if total_length >= MAX_CONTEXT_LENGTH:
                    break
            
            context = "\n\n".join(context_parts)
            
            # Log danh sách chunks đã chọn từ template-gen
            log("=" * 80)
            log("SELECTED CHUNKS FROM TEMPLATE-GEN:")
            for idx, result in enumerate(selected_chunks[:len(context_parts)]):
                metadata = result.get('metadata', {})
                doc = result.get('document', '')
                similarity = result.get('cosine_similarity', 0.0)
                
                log(f"\n--- Selected Chunk {idx+1}/{len(context_parts)} ---")
                log(f"  Type: {metadata.get('chunk_type', 'unknown')}")
                log(f"  Section Title: {metadata.get('section_title', 'N/A')}")
                log(f"  Section ID: {metadata.get('section_id', 'N/A')}, Part Num: {metadata.get('part_num', 'N/A')}")
                log(f"  Similarity: {similarity:.4f}")
                log(f"  Length: {len(doc)} chars")
                log(f"  Source: {metadata.get('source', 'N/A')}")
                log(f"  File Path: {metadata.get('file_path', 'N/A')}")
                log(f"  Content (first 200 chars): {doc[:200]}...")
            log("=" * 80)
            
            log(f"Context from GEN: {len(context)} chars, {len(context_parts)} chunks, "
                f"types: {[r.get('metadata', {}).get('chunk_type') for r in selected_chunks[:len(context_parts)]]}")
            
            # === TẦNG 2A: Thử dùng Gemini 2.5 Flash-Lite trước ===
            log("Attempting to generate answer using Gemini 2.5 Flash-Lite")
            from services.gemini_service import GeminiService
            gemini_service = GeminiService()
            
            gemini_answer = gemini_service.ask_question(
                question=question,
                context=context,
                conversation_history=conversation_section
            )
            
            if gemini_answer:
                # Gemini thành công
                answer_clean = gemini_answer.strip()
                answer_clean = re.sub(r'^(bambo|trợ lý)\s*[:\-]\s*', '', answer_clean, flags=re.IGNORECASE)
                answer_clean = normalize_answer_for_tts(answer_clean)
                
                log(f"Generated answer from Gemini: {answer_clean[:100]}...")
                log(f"Redirect: None (template-gen không có redirect)")
                
                log_voice_processing("answer_generated", f"Answer: {answer_clean[:100]}...")
                log_function_result("RAGService.ask_question", answer_clean)
                self._append_history(normalized_session_id, "assistant", answer_clean)
                
                return {
                    "answer": answer_clean,
                    "redirect": None  # Template-gen không có redirect
                }
            
            # === TẦNG 2B: Fallback xuống qwen3:0.6b nếu Gemini thất bại ===
            log("Gemini failed or exhausted all keys, falling back to qwen3:0.6b")
            # Sử dụng model gen để tạo câu trả lời
            enhanced_query = f"""
                Bạn là Bambo - lễ tân số của Co-opBank. Sử dụng dữ kiện nằm trong phần THÔNG TIN bên dưới để trả lời khách hàng bằng tiếng Việt.
                Lưu ý: 
                    - Chọn lọc dữ kiện trong THÔNG TIN để trả lời
                    - Chọn chi tiết liên quan nhất, ngữ điệu dễ chịu, trả lời đầy đủ không cứng nhắc.
                    - Không dùng bullet, in đậm, kí tự đặc biệt hay mã, emoji.
                    - Trả lời trực tiếp nội dung, không thêm tiền tố kiểu "Bambo:" hay "Trợ lý:".

                {conversation_section}
                THÔNG TIN:
                {context}

                CÂU HỎI: {question}

                TRẢ LỜI:
                """
            
            # Generate answer using qwen3:0.6b model
            log("Generating answer using qwen3:0.6b model from GEN collection")
            answer = self.generation_model.invoke(enhanced_query)
            
            # Clean answer
            answer_clean = answer.strip()
            answer_clean = re.sub(r'^(bambo|trợ lý)\s*[:\-]\s*', '', answer_clean, flags=re.IGNORECASE)
            if '`</think>`' in answer:
                think_parts = answer.split('`</think>`')
                if len(think_parts) > 1:
                    answer_clean = think_parts[1].strip()
            answer_clean = normalize_answer_for_tts(answer_clean)
            
            # KHÔNG dùng redirect cho template-gen (chỉ dùng cho template-qa)
            log(f"Generated answer from qwen3:0.6b: {answer_clean[:100]}...")
            log(f"Redirect: None (template-gen không có redirect)")
            
            log_voice_processing("answer_generated", f"Answer: {answer_clean[:100]}...")
            log_function_result("RAGService.ask_question", answer_clean)
            self._append_history(normalized_session_id, "assistant", answer_clean)
            
            return {
                "answer": answer_clean,
                "redirect": None  # Template-gen không có redirect
            }
            
        except Exception as e:
            log(f"RAG question processing error: {str(e)}", 'ERROR')
            error_msg = "Xin lỗi, đã có lỗi xảy ra khi xử lý câu hỏi của bạn. Vui lòng thử lại sau."
            log_function_result("RAGService.ask_question", error=error_msg)
            return {"answer": error_msg, "redirect": None}

    

    def get_last_audio_file(self) -> str:
        """Lấy audio file từ lần streaming gần nhất"""
        return getattr(self, '_last_audio_file', None)
    
    def get_last_streaming_result(self):
        """Lấy redirect và filtered_answer từ lần streaming gần nhất"""
        redirect = getattr(self, '_last_redirect', None)
        filtered_answer = getattr(self, '_last_filtered_answer', None)
        return redirect, filtered_answer
    
    def is_available(self) -> bool:
        """Check if RAG service is available"""
        return self.qa_collection is not None and self.gen_collection is not None





