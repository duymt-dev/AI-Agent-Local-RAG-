"""
Script để tạo audio cache (MP3) cho tất cả câu trả lời trong collection template-qa
Chạy script này để pre-generate tất cả audio files từ đáp án trong Question_coopBank.txt
"""

import os
import sys
import hashlib
import json
import chromadb
from pathlib import Path

# Thêm đường dẫn gốc vào sys.path
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Import sau khi đã thêm root dir
try:
    from gtts import gTTS
    print(" gTTS module imported successfully")
except ImportError:
    print(" gTTS not found. Please install: pip install gTTS")
    sys.exit(1)


class AudioCacheGenerator:
    def __init__(self):
        self.cache_dir = "static/audio/cache/"
        self.mapping_file = "embeddings/audio_mapping.json"
        self.chroma_db_path = "embeddings/chroma_db"
        self.collection_name = "template-qa"
        self.language = 'vi'
        self.slow = False
        self.speed_multiplier = 1.3  # Tăng tốc 30%
        
        # Tạo thư mục cache nếu chưa có
        os.makedirs(self.cache_dir, exist_ok=True)
        print(f" Cache directory: {self.cache_dir}")
        print(f" Using gTTS with Vietnamese language")
        print(f" Speed multiplier: {self.speed_multiplier}x")
    
    def normalize_text_for_tts(self, text: str) -> str:
        """
        Chuẩn hóa text trước khi chuyển sang TTS:
        - Mở rộng các từ viết tắt phổ biến
        - Thay thế ký hiệu đặc biệt
        - Xử lý tên riêng
        """
        if not text:
            return ""
        
        import re
        
        # Dictionary các từ viết tắt và cách đọc
        abbreviations = {
            r'\bQTDND\b': 'Quỹ tín dụng nhân dân',
            r'\bNHNN\b': 'Ngân hàng Nhà nước',
            r'\bTCTD\b': 'tổ chức tín dụng',
            r'\bCF[\-\s]?eBank\b': 'CF eBank',
            r'\bDN\b': 'doanh nghiệp',
            r'\bCN\b': 'chi nhánh',
            r'\bATM\b': 'A T M',
            r'\bSMS\b': 'S M S',
            r'\bPIN\b': 'P I N',
            r'\bVNPAY\b': 'V N Pay',
            r'\bPOS\b': 'P O S',
            r'\bVietQR\b': 'Viet Q R',
        }
        
        # Xử lý tên riêng
        normalized = text.replace('Co-opBank', 'Co ốp Bank')
        normalized = normalized.replace('co-opbank', 'co ốp bank')
        normalized = normalized.replace('CoopBank', 'Co ốp Bank')
        normalized = normalized.replace('coopbank', 'co ốp bank')
        
        # Thay thế ký hiệu đặc biệt
        normalized = normalized.replace('&', ' và ')
        normalized = normalized.replace('/', ' trên ')
        normalized = normalized.replace(':', ' hai chấm ')
        normalized = normalized.replace('*', '')
        normalized = normalized.replace('"', '')
        normalized = normalized.replace("'", '')
        
        # Mở rộng từ viết tắt
        for pattern, replacement in abbreviations.items():
            normalized = re.sub(pattern, replacement, normalized, flags=re.IGNORECASE)
        
        # Loại bỏ các ký hiệu đặc biệt khác
        bullet_chars = re.compile(r'[•·▪●►]+')
        symbol_strip = re.compile(r'[`~^_<>\[\]\{\}\\|]+')
        
        normalized = bullet_chars.sub(', ', normalized)
        normalized = symbol_strip.sub(' ', normalized)
        
        # Gom khoảng trắng
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
        
    def load_qa_collection(self):
        """Load collection template-qa từ ChromaDB"""
        try:
            print(f"\n Loading collection '{self.collection_name}' from ChromaDB...")
            client = chromadb.PersistentClient(path=self.chroma_db_path)
            collection = client.get_collection(self.collection_name)
            print(f" Collection loaded successfully")
            return collection
        except Exception as e:
            print(f" Error loading collection: {e}")
            return None
    
    def extract_answers(self, collection):
        """Lấy tất cả documents và trích xuất phần đáp án (sau 'A :' hoặc 'A:')"""
        print("\n Extracting answers from documents...")
        
        # Lấy tất cả documents
        all_data = collection.get()
        documents = all_data.get('documents', [])
        
        print(f" Found {len(documents)} documents in collection")
        
        answers = []
        for i, doc in enumerate(documents, 1):
            # Tìm đáp án sau "A :" hoặc "A:"
            answer = None
            
            if "A :" in doc:
                answer = doc.split("A :")[1].strip()
            elif "A:" in doc:
                answer = doc.split("A:")[1].strip()
            
            if answer:
                # Loại bỏ dấu ngoặc kép thừa ở đầu nếu có
                answer = answer.strip('"').strip()
                answers.append(answer)
                print(f"  [{i}] {answer[:70]}...")
            else:
                print(f"  [{i}] ⚠️  No answer found in document")
        
        print(f"\n Extracted {len(answers)} answers")
        return answers
    
    def generate_audio_file(self, text: str, output_path: str):
        """Tạo file MP3 từ text sử dụng gTTS với speed control - đồng bộ với logic trong rag_service.py"""
        try:
            from pydub import AudioSegment
            
            # Normalize text trước khi tạo audio
            normalized_text = self.normalize_text_for_tts(text)
            
            # Generate audio file với gTTS - giống hệt logic trong rag_service.py
            tts = gTTS(text=normalized_text, lang='vi', slow=False)
            tts.save(output_path)
            
            # Áp dụng tăng tốc độ - giống hệt logic trong rag_service.py
            sound = AudioSegment.from_mp3(output_path)
            faster_sound = sound.speedup(playback_speed=1.3)  # Nhanh 30%
            faster_sound.export(output_path, format="mp3")
            
            return True
        except Exception as e:
            print(f" Error generating audio: {e}")
            return False
    
    def create_audio_cache(self, answers: list):
        """Tạo audio cache cho tất cả đáp án"""
        print(f"\n🎵 Starting audio generation for {len(answers)} answers...")
        print(f"🎤 Using gTTS (Google Text-to-Speech) - Vietnamese")
        print("=" * 80)
        
        audio_mapping = {}
        success_count = 0
        skip_count = 0
        error_count = 0
        
        for i, answer in enumerate(answers, 1):
            # Tạo hash cho tên file
            answer_hash = hashlib.md5(answer.encode('utf-8')).hexdigest()[:12]
            audio_filename = f"qa_{answer_hash}.mp3"
            audio_path = os.path.join(self.cache_dir, audio_filename)
            
            print(f"\n[{i}/{len(answers)}] Processing...")
            print(f"  Original text: {answer[:60]}...")
            
            # Normalize để preview
            normalized = self.normalize_text_for_tts(answer)
            if normalized != answer:
                print(f"  Normalized: {normalized[:60]}...")
            
            print(f"  File: {audio_filename}")
            
            # Kiểm tra xem file đã tồn tại chưa
            if os.path.exists(audio_path):
                print(f"  ⏭️  File already exists, skipping...")
                audio_mapping[answer] = audio_filename
                skip_count += 1
                continue
            
            # Tạo audio file
            print(f"  🎵 Generating audio with gTTS...")
            success = self.generate_audio_file(answer, audio_path)
            
            if success:
                # Kiểm tra file size để đảm bảo file được tạo đúng
                if os.path.exists(audio_path):
                    file_size = os.path.getsize(audio_path)
                    print(f"   Audio created successfully ({file_size} bytes)")
                    audio_mapping[answer] = audio_filename
                    success_count += 1
                else:
                    print(f"   File not created")
                    error_count += 1
            else:
                print(f"   Failed to create audio")
                error_count += 1
        
        print("\n" + "=" * 80)
        print(f"📊 Summary:")
        print(f"   Successfully created: {success_count}")
        print(f"  ⏭️  Skipped (already exists): {skip_count}")
        print(f"   Errors: {error_count}")
        print(f"  📝 Total in mapping: {len(audio_mapping)}")
        
        return audio_mapping
    
    def save_mapping(self, audio_mapping: dict):
        """Lưu mapping vào file JSON"""
        print(f"\n💾 Saving audio mapping to {self.mapping_file}...")
        
        try:
            with open(self.mapping_file, 'w', encoding='utf-8') as f:
                json.dump(audio_mapping, f, ensure_ascii=False, indent=2)
            print(f" Mapping saved successfully with {len(audio_mapping)} entries")
            return True
        except Exception as e:
            print(f" Error saving mapping: {e}")
            return False
    
    def load_existing_mapping(self):
        """Load mapping hiện có nếu có"""
        if os.path.exists(self.mapping_file):
            try:
                with open(self.mapping_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading existing mapping: {e}")
        return {}
    
    def run(self):
        """Chạy toàn bộ quá trình tạo audio cache"""
        print("=" * 80)
        print("🎵 AUDIO CACHE GENERATOR FOR TEMPLATE-QA")
        print("=" * 80)
        
        # Load collection
        collection = self.load_qa_collection()
        if not collection:
            print(" Cannot proceed without collection")
            return False
        
        # Extract answers
        answers = self.extract_answers(collection)
        if not answers:
            print(" No answers found to process")
            return False
        
        # Show existing mapping info
        existing_mapping = self.load_existing_mapping()
        if existing_mapping:
            print(f"\n📋 Found existing mapping with {len(existing_mapping)} entries")
        
        # Confirm before proceeding
        print(f"\n⚠️  About to generate {len(answers)} audio files using gTTS")
        print(f"⚠️  Internet connection required!")
        user_input = input("Continue? (y/n): ").strip().lower()
        
        if user_input != 'y':
            print(" Operation cancelled by user")
            return False
        
        # Create audio cache
        audio_mapping = self.create_audio_cache(answers)
        
        # Save mapping
        if audio_mapping:
            self.save_mapping(audio_mapping)
            print("\n Audio cache generation completed successfully!")
            return True
        else:
            print("\n No audio files were created")
            return False


def main():
    """Main function"""
    generator = AudioCacheGenerator()
    success = generator.run()
    
    if success:
        print("\n" + "=" * 80)
        print("🎉 ALL DONE!")
        print("=" * 80)
        print("\n📁 Audio files location: static/audio/cache/")
        print("📋 Mapping file: embeddings/audio_mapping.json")
        print("\n💡 Tip: The TTS service will automatically use these cached files")
    else:
        print("\n Process failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
