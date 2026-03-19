# -*- coding: utf-8 -*-
import os
import torch
import glob
import pandas as pd
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
try:
    # When imported as a package module (e.g., from routes), use relative import
    from .embedding_chroma import create_chroma_vector_store, search_chroma_cosine
except Exception:
    # Fallback for running this file directly from embeddings folder
    from embedding_chroma import create_chroma_vector_store, search_chroma_cosine

# Gốc thư mục của module (không đổi CWD toàn cục)
script_dir = os.path.dirname(os.path.abspath(__file__))

# ======================
# CONFIG
# ======================
EMBEDDING_MODEL_ID = "BAAI/bge-m3"
SAVE_PATH = os.path.join(script_dir, "chroma_db")
QA_FILE = os.path.join(script_dir, "Question_coopBank.xlsx")
GEN_FOLDER = os.path.join(script_dir, "source_documents")

def determine_redirect(question, answer):
    """Xác định redirect URL dựa trên câu hỏi và câu trả lời - 3 REDIRECT"""
    question_lower = question.lower()
    answer_lower = answer.lower()
    
    # # Hardcode redirect cho đặt lịch hẹn (check answer cụ thể)
    # schedule_answer = "Dạ, Quý khách có thể đặt lịch hẹn trực tiếp trên màn hình của tôi. Xin mời Quý khách chọn dịch vụ cần thực hiện và thời gian phù hợp ạ."
    # if answer.strip() == schedule_answer or schedule_answer.lower() in answer_lower:
    #     return "/schedule"
    
    # # Hardcode redirect cho khảo sát (check answer cụ thể)
    # evaluation_answer = "Chúng tôi luôn mong muốn lắng nghe ý kiến của Quý khách. Xin mời Quý khách thực hiện khảo sát nhanh trên màn hình để giúp Co-opBank nâng cao chất lượng dịch vụ"
    # if answer.strip() == evaluation_answer or evaluation_answer.lower() in answer_lower:
    #     return "/evaluation"
    
    # # Redirect cho đặt lịch hẹn (logic cũ - đã comment)
    # if any(keyword in question_lower for keyword in ['đặt lịch', 'lịch hẹn', 'hẹn', 'appointment', 'schedule']):
    #     return "/schedule"
    
    # # Redirect cho góp ý dịch vụ (logic cũ - đã comment)
    # if any(keyword in question_lower for keyword in ['góp ý', 'đánh giá', 'khảo sát', 'feedback', 'evaluation']):
    #     return "/evaluation"
    
    # # Redirect cho hướng dẫn vị trí
    # if any(keyword in question_lower for keyword in ['ở đâu', 'quầy giao dịch', 'nhà vệ sinh', 'atm', 'rút tiền', 'dịch vụ khách hàng', 'bộ phận']):
    #     return "/redirection"
    
    # Mặc định không redirect
    return None

# KHÔNG DÙNG NỮA - Chỉ dùng redirect cho template-qa, không dùng cho template-gen
# def determine_redirect_for_chunk(chunk_text, filename):
#     """Xác định redirect URL dựa trên nội dung chunk - 3 REDIRECT"""
#     chunk_lower = chunk_text.lower()
#     
#     # Redirect cho đặt lịch hẹn
#     if any(keyword in chunk_lower for keyword in ['đặt lịch', 'lịch hẹn', 'hẹn', 'appointment', 'schedule']):
#         return "/schedule"
#     
#     # Redirect cho góp ý dịch vụ  
#     if any(keyword in chunk_lower for keyword in ['góp ý', 'đánh giá', 'khảo sát', 'feedback', 'evaluation']):
#         return "/evaluation"
#     
#     # Redirect cho hướng dẫn vị trí
#     if any(keyword in chunk_lower for keyword in ['ở đâu', 'quầy giao dịch', 'nhà vệ sinh', 'atm', 'rút tiền', 'dịch vụ khách hàng', 'bộ phận']):
#         return "/redirection"
#     
#     # Mặc định không redirect
#     return None

def _normalize_column_name(name: str) -> str:
    """Chuẩn hóa tên cột để so khớp linh hoạt."""
    return (name or "").strip().lower().replace(" ", "").replace("_", "")


def _load_qa_pairs_from_excel(qa_file):
    """Đọc QA pairs từ file Excel có hai cột Câu hỏi/Trả lời."""
    df = pd.read_excel(qa_file, dtype=str).fillna("")
    if df.empty:
        print("Excel file is empty")
        return []
    
    normalized_columns = {_normalize_column_name(col): col for col in df.columns}
    
    question_col = None
    answer_col = None
    for norm, original in normalized_columns.items():
        if norm in {"câuhỏi", "cauhoi", "question"}:
            question_col = original
        if norm in {"trảlời", "traloi", "answer"}:
            answer_col = original
    
    if not question_col or not answer_col:
        raise ValueError("Excel file must contain columns 'Câu hỏi' and 'Trả lời'")
    
    pairs = []
    for _, row in df.iterrows():
        question = (row.get(question_col) or "").strip()
        answer = (row.get(answer_col) or "").strip()
        if question and answer:
            pairs.append((question, answer))
    return pairs


def _load_qa_pairs_from_txt(qa_file):
    """Đọc QA pairs từ file txt theo định dạng cũ."""
    with open(qa_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    sections = content.split('\n\n')
    pairs = []
    for section in sections:
        if not section.strip():
            continue
        
        lines = section.strip().split('\n')
        question = ""
        answer = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith('Q:'):
                question = line[2:].strip()
            elif line.startswith('A:'):
                answer = line[2:].strip()
            elif line.startswith('Q :'):
                question = line[3:].strip()
            elif line.startswith('A :'):
                answer = line[3:].strip()
            elif line.startswith('A'):
                answer = line[1:].strip()
        
        if question and answer:
            pairs.append((question, answer))
    return pairs


def create_qa_chunks(qa_file):
    """
    Tạo chunks từ file QA (Question-Answer)
    """
    print(f"Reading QA file: {qa_file}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"File exists: {os.path.exists(qa_file)}")
    qa_chunks = []
    
    try:
        ext = os.path.splitext(qa_file)[1].lower()
        if ext in {'.xlsx', '.xls'}:
            qa_pairs = _load_qa_pairs_from_excel(qa_file)
        else:
            qa_pairs = _load_qa_pairs_from_txt(qa_file)
        
        for question, answer in qa_pairs:
            doc_content = f"Q: {question}\nA: {answer}"
            redirect = determine_redirect(question, answer)
            
            metadata = {
                "type": "qa",
                "question": question,
                "answer": answer,
                "source": qa_file,
                "redirect": redirect
            }
            
            qa_chunks.append(Document(
                page_content=doc_content,
                metadata=metadata
            ))
    
    except Exception as e:
        print(f"Error reading QA file: {e}")
    
    return qa_chunks

def create_text_chunks(folder_path):
    """
    Tạo chunks từ các file text trong folder với logic tối ưu:
    1. Ưu tiên chunk theo section (nếu có marker ---)
    2. Nếu section ngắn (< 800 chars), giữ nguyên section
    3. Nếu section dài, chunk với overlap
    4. Fallback: chunk theo ký tự (cho file không có section markers)
    """
    print(f"Reading folder: {folder_path}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Folder exists: {os.path.exists(folder_path)}")
    text_chunks = []
    
    try:
        # Tìm tất cả file .txt trong folder
        txt_files = glob.glob(os.path.join(folder_path, "*.txt"))
        print(f"Found {len(txt_files)} txt files")
        
        for file_path in txt_files:
            print(f"  Reading file: {os.path.basename(file_path)}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Kiểm tra xem có section markers (---) không
                if '---' in content:
                    # Chunk theo section
                    sections = content.split('---')
                    chunk_id = 0
                    section_count = 0
                    
                    for section_idx, section in enumerate(sections):
                        section = section.strip()
                        if not section:
                            continue
                        
                        # Parse section: lấy tiêu đề và nội dung
                        lines = section.split('\n')
                        title = ""
                        body_lines = []
                        
                        for line in lines:
                            line_stripped = line.strip()
                            if line_stripped.startswith('#'):
                                # Lấy tiêu đề (bỏ # và khoảng trắng)
                                title = line_stripped.lstrip('#').strip()
                            elif line_stripped:  # Bỏ qua dòng trống
                                body_lines.append(line)
                        
                        body_text = '\n'.join(body_lines).strip()
                        
                        if not body_text:
                            continue
                        
                        section_count += 1
                        
                        # Strategy 1: Nếu section ngắn (<= 800 chars), giữ nguyên
                        if len(body_text) <= 800:
                            text_chunks.append(Document(
                                page_content=body_text,
                                metadata={
                                    "type": "general",
                                    "source": os.path.basename(file_path),
                                    "section_title": title or "",
                                    "section_id": section_idx,
                                    "chunk_id": chunk_id,
                                    "file_path": file_path,
                                    "chunk_type": "full_section",
                                    "redirect": None
                                }
                            ))
                            chunk_id += 1
                            print(f"    Section '{title[:50]}...': {len(body_text)} chars → full section chunk")
                        
                        # Strategy 2: Nếu section dài, chunk với overlap
                        else:
                            chunk_size = 800
                            overlap = 100
                            start = 0
                            part_num = 0
                            
                            while start < len(body_text):
                                end = start + chunk_size
                                chunk_text = body_text[start:end]
                                
                                # Tìm vị trí kết thúc câu gần nhất
                                if end < len(body_text):
                                    last_period = chunk_text.rfind('.')
                                    last_newline = chunk_text.rfind('\n')
                                    last_question = chunk_text.rfind('?')
                                    last_exclamation = chunk_text.rfind('!')
                                    last_break = max(last_period, last_newline, last_question, last_exclamation)
                                    
                                    if last_break > chunk_size // 2:  # Nếu tìm được break point hợp lý
                                        chunk_text = chunk_text[:last_break + 1]
                                        end = start + last_break + 1
                                
                                if chunk_text.strip():
                                    text_chunks.append(Document(
                                        page_content=chunk_text.strip(),
                                        metadata={
                                            "type": "general",
                                            "source": os.path.basename(file_path),
                                            "section_title": title or "",
                                            "section_id": section_idx,
                                            "chunk_id": chunk_id,
                                            "file_path": file_path,
                                            "chunk_type": "section_part",
                                            "part_num": part_num,
                                            "redirect": None
                                        }
                                    ))
                                    chunk_id += 1
                                    part_num += 1
                                
                                # Di chuyển start với overlap
                                start = end - overlap
                            
                            print(f"    Section '{title[:50]}...': {len(body_text)} chars → {part_num} chunks with overlap")
                    
                    print(f"  Processed {section_count} sections from {os.path.basename(file_path)}")
                
                else:
                    # Fallback: Chunk theo ký tự (logic cũ cho file không có section markers)
                    chunk_size = 800
                    overlap = 100
                    start = 0
                    chunk_id = 0
                    
                    while start < len(content):
                        end = start + chunk_size
                        chunk_text = content[start:end]
                        
                        # Tìm vị trí kết thúc câu gần nhất
                        if end < len(content):
                            last_period = chunk_text.rfind('.')
                            last_newline = chunk_text.rfind('\n')
                            last_question = chunk_text.rfind('?')
                            last_exclamation = chunk_text.rfind('!')
                            last_break = max(last_period, last_newline, last_question, last_exclamation)
                            
                            if last_break > chunk_size // 2:  # Nếu tìm được break point hợp lý
                                chunk_text = chunk_text[:last_break + 1]
                                end = start + last_break + 1
                        
                        if chunk_text.strip():
                            text_chunks.append(Document(
                                page_content=chunk_text.strip(),
                                metadata={
                                    "type": "general",
                                    "source": os.path.basename(file_path),
                                    "chunk_id": chunk_id,
                                    "file_path": file_path,
                                    "chunk_type": "character_based",
                                    "redirect": None
                                }
                            ))
                            chunk_id += 1
                        
                        # Di chuyển start với overlap
                        start = end - overlap
                    
                    print(f"  Processed {chunk_id} character-based chunks from {os.path.basename(file_path)}")
                    
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")
                continue
    
    except Exception as e:
        print(f"Error reading folder: {e}")
    
    return text_chunks

def create_separate_collections():
    """
    Tạo 2 collection riêng biệt: template-qa và template-gen
    """
    print("Starting to create 2 separate collections with ChromaDB")
    print("Collection 1: template-qa (from Question_coopBank.txt)")
    print("Collection 2: template-gen (from source_documents)")

    # Thread configuration is handled centrally in RAGService to avoid
    # RuntimeError: "cannot set number of interop threads after parallel work has started"

    embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_ID,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        show_progress=True
    )

    # ======================
    # TẠO COLLECTION TEMPLATE-QA
    # ======================
    print("\n" + "="*50)
    print("CREATING COLLECTION TEMPLATE-QA")
    print("="*50)
    
    qa_chunks = create_qa_chunks(QA_FILE)
    print(f"QA chunks: {len(qa_chunks)}")
    
    if qa_chunks:
        qa_collection = create_chroma_vector_store(
            qa_chunks, 
            embedding_model, 
            SAVE_PATH, 
            collection_name="template-qa"
        )
        print(f"Collection 'template-qa' created with {len(qa_chunks)} documents")
    else:
        print("No QA chunks to create collection")
        qa_collection = None

    # ======================
    # TẠO COLLECTION TEMPLATE-GEN
    # ======================
    print("\n" + "="*50)
    print("CREATING COLLECTION TEMPLATE-GEN")
    print("="*50)
    
    gen_chunks = create_text_chunks(GEN_FOLDER)
    print(f"GEN chunks: {len(gen_chunks)}")
    
    if gen_chunks:
        gen_collection = create_chroma_vector_store(
            gen_chunks, 
            embedding_model, 
            SAVE_PATH, 
            collection_name="template-gen"
        )
        print(f"Collection 'template-gen' created with {len(gen_chunks)} documents")
    else:
        print("No GEN chunks to create collection")
        gen_collection = None

    # ======================
    # TEST SEARCH
    # ======================
    print("\n" + "="*50)
    print("TEST SEARCH")
    print("="*50)
    
    # Test search trong template-qa
    if qa_collection:
        print("\nTest search in template-qa:")
        query_qa = "I want to make an appointment"
        results_qa = search_chroma_cosine(qa_collection, query_qa, embedding_model, k=3, threshold=0.5)
        
        print(f"Query: {query_qa}")
        print("Template-QA Results:")
        for i, result in enumerate(results_qa):
            print(f"\nResult {i+1}:")
            print(f"  Cosine Similarity: {result['cosine_similarity']:.4f}")
            content_preview = result['document'][:100].encode('ascii', 'ignore').decode('ascii')
            print(f"  Content: {content_preview}...")
            # Safe metadata printing
            try:
                print(f"  Metadata: {result['metadata']}")
            except UnicodeEncodeError:
                metadata_str = str(result['metadata']).encode('ascii', 'ignore').decode('ascii')
                print(f"  Metadata: {metadata_str}")
    
    # Test search trong template-gen
    if gen_collection:
        print("\nTest search in template-gen:")
        query_gen = "Board of Directors"
        results_gen = search_chroma_cosine(gen_collection, query_gen, embedding_model, k=3, threshold=0.5)
        
        print(f"Query: {query_gen}")
        print("Template-GEN Results:")
        for i, result in enumerate(results_gen):
            print(f"\nResult {i+1}:")
            print(f"  Cosine Similarity: {result['cosine_similarity']:.4f}")
            content_preview = result['document'][:100].encode('ascii', 'ignore').decode('ascii')
            print(f"  Content: {content_preview}...")
            # Safe metadata printing
            try:
                print(f"  Metadata: {result['metadata']}")
            except UnicodeEncodeError:
                metadata_str = str(result['metadata']).encode('ascii', 'ignore').decode('ascii')
                print(f"  Metadata: {metadata_str}")
    
    print(f"\nCompleted! Created 2 separate collections:")
    print(f"   template-qa: {len(qa_chunks) if qa_chunks else 0} documents")
    print(f"   template-gen: {len(gen_chunks) if gen_chunks else 0} documents")

if __name__ == "__main__":
    create_separate_collections()
