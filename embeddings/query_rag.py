import os
import torch
import time
from typing import Dict, List

from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain_ollama import OllamaLLM
from embedding_chroma import load_chroma_vector_store, search_chroma_cosine
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain.prompts import PromptTemplate
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever


# ======================= MODEL LOADING =========================
def load_embedding_model(model_id: str) -> Embeddings:
    """Tải embedding model (ổn định, dùng CPU, có normalize)."""
    try:
        return HuggingFaceEmbeddings(
            model_name=model_id,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
            show_progress=True
        )
    except Exception as e:
        print(f"Loi khi load embedding model: {e}")
        return None


def load_ollama_model(model_name: str = "qwen3:1.7b", base_url: str = None) -> OllamaLLM:
    """Kết nối Ollama model (phiên bản ổn định, có stream)."""
    try:
        # Use config if base_url not provided
        if base_url is None:
            from config import Config
            base_url = Config.OLLAMA_BASE_URL
            
        return OllamaLLM(
            model=model_name,
            base_url=base_url,
            temperature=0.4,
            num_predict=1024,
            top_p=0.4,
            callbacks=[StreamingStdOutCallbackHandler()]
        )
    except Exception as e:
        print(f"Loi khi load Ollama model: {e}")
        return None


def load_chroma_vector_store_wrapper(vector_store_path: str, embedding_model: Embeddings):
    """Load ChromaDB vector store."""
    try:
        if not os.path.exists(vector_store_path):
            print(f"Khong tim thay ChromaDB tai: {vector_store_path}")
            return None

        return load_chroma_vector_store(embedding_model, vector_store_path, collection_name="template-qa")
    except Exception as e:
        print(f"Loi khi load ChromaDB: {e}")
        return None


# ======================= CUSTOM MULTI-QUERY FUNCTIONS =========================
def generate_multi_queries(original_query: str, generation_model) -> List[str]:
    """Tạo nhiều biến thể query từ query gốc"""
    try:
        multi_query_prompt = f"""
        Ban la tro ly AI giup cai thien ket qua tim kiem cho ngan hang Co-opBank.

        Hay tao 5 bien the khac nhau cua cau hoi sau de tim kiem thong tin lien quan:
        - Su dung tu khoa va tu dong nghia khac nhau
        - Cu the hoa hoac tong quat hoa cau hoi  
        - Tap trung vao cac khia canh khac nhau
        - Su dung ngon ngu ky thuat va don gian
        - Dien dat lai duoi dang cau khang dinh

        Cau hoi goc: {original_query}

        Xuat cac bien the duoi dang danh sach danh so:
        1.
        2.
        3.
        4.
        5.
        """
        
        if generation_model:
            result = generation_model.invoke(multi_query_prompt)
            if isinstance(result, dict):
                content = result.get("result") or result.get("answer") or str(result)
            else:
                content = str(result)
            
            # Parse queries từ response
            lines = content.strip().split('\n')
            queries = [original_query]  # Luôn bao gồm query gốc
            
            for line in lines:
                line = line.strip()
                if line and line[0].isdigit() and '.' in line:
                    query = line.split('.', 1)[1].strip()
                    if query and len(query) > 5:  # Chỉ lấy query có ý nghĩa
                        queries.append(query)
            
            return queries[:6]  # Tối đa 6 queries (1 gốc + 5 biến thể)
        else:
            return [original_query]
            
    except Exception as e:
        print(f"Loi khi tao multi queries: {e}")
        return [original_query]


def multi_query_retrieval(chroma_collection, embedding_model, generation_model, query: str, k: int = 10) -> List[Document]:
    """Custom multi-query retrieval với RRF (Reciprocal Rank Fusion)"""
    
    # Tạo multiple queries
    multi_queries = generate_multi_queries(query, generation_model)
    print(f"Generated {len(multi_queries)} query variants:")
    for i, q in enumerate(multi_queries):
        print(f"  {i+1}. {q}")
    
    # Lấy documents cho từng query
    all_query_results = []
    doc_scores = {}
    
    for query_variant in multi_queries:
        results = search_chroma_cosine(
            chroma_collection, 
            query_variant, 
            embedding_model,
            k=k, 
            threshold=0.5
        )
        all_query_results.append(results)
    
    # === RRF (Reciprocal Rank Fusion) ===
    rrf_k = 60  # RRF constant
    for query_idx, results in enumerate(all_query_results):
        for rank, result in enumerate(results):
            doc_content = result['document']
            doc_id = hash(doc_content)
            
            # RRF formula: 1 / (k + rank + 1)
            rrf_score = 1.0 / (rrf_k + rank + 1)
            
            if doc_id in doc_scores:
                # Document đã tồn tại, cộng RRF score
                doc_scores[doc_id]['rrf_score'] += rrf_score
                doc_scores[doc_id]['count'] += 1
                doc_scores[doc_id]['ranks'].append(rank)
            else:
                # Document mới
                doc_scores[doc_id] = {
                    'rrf_score': rrf_score,
                    'count': 1,
                    'ranks': [rank],
                    'document': doc_content,
                    'metadata': result['metadata'],
                    'cosine_similarity': result['cosine_similarity']
                }
    
    # Sắp xếp theo RRF score (cao nhất trước)
    sorted_docs = sorted(doc_scores.values(), key=lambda x: x['rrf_score'], reverse=True)
    
    print(f"\nRRF Results (Top 5):")
    for i, doc_data in enumerate(sorted_docs[:5]):
        print(f"  {i+1}. RRF Score: {doc_data['rrf_score']:.4f}, Count: {doc_data['count']}, Ranks: {doc_data['ranks']}")
    
    # Tạo Document objects
    documents = []
    for doc_data in sorted_docs[:k]:
        doc = Document(
            page_content=doc_data['document'],
            metadata=doc_data['metadata']
        )
        documents.append(doc)
    
    return documents


# ======================= CHROMA COSINE SIMILARITY FUNCTIONS =========================
def get_best_document_with_chroma_cosine(collection, query, embedding_model, k=20, threshold=0.5):
    """Lấy document có cosine similarity cao nhất từ ChromaDB."""
    try:
        # Tìm kiếm với ChromaDB
        results = search_chroma_cosine(collection, query, embedding_model, k, threshold)
        
        if not results:
            print(" Không tìm thấy documents nào")
            return None, None
        
        # Lấy kết quả tốt nhất
        best_result = results[0]
        best_doc_content = best_result['document']
        best_cosine = best_result['cosine_similarity']
        best_metadata = best_result['metadata']
        
        # Tạo Document object
        from langchain_core.documents import Document
        best_doc = Document(
            page_content=best_doc_content,
            metadata=best_metadata
        )
        
        print(f"\n ChromaDB Cosine Similarity Scores (Top 5):")
        for i, result in enumerate(results[:5]):
            print(f"  {i+1}. Cosine: {result['cosine_similarity']:.4f}")
            print(f"     Content: {result['document'][:100]}...")
            print()
        
        print(f"Best match: Cosine similarity = {best_cosine:.4f}")
        print(f"   Content: {best_doc_content[:200]}...")
        print(f"   Metadata: {best_metadata}")
        
        return best_doc, best_cosine
        
    except Exception as e:
        print(f"Loi khi lay cosine scores: {e}")
        return None, None


# ======================= QUERY PIPELINE =========================
def query_rag_chroma(query: str, generation_model, chroma_collection, embedding_model) -> dict:
    """Query RAG sử dụng ChromaDB với cosine similarity."""
    
    t_total_start = time.perf_counter()
    
    if not chroma_collection:
        answer = "❌ ChromaDB chưa được khởi tạo. Vui lòng kiểm tra lại vector store."
        print(f"\n🧠 Câu hỏi: {query}\n💬 {answer}")
        return {"query": query, "answer": answer, "source_chunks": [], "redirect": None, "total_ms": 0}

    try:
        # === PROMPT TỐI ƯU ===
        vietnamese_query = f"""
        Bạn là lễ tân thông minh của Ngân hàng Hợp tác xã Việt Nam (Co-opBank).
        Nhiệm vụ của bạn là BẮT BUỘC trả lời các câu hỏi của khách hàng dựa trên dữ liệu Q&A được nhận từ 1 list các chunk có chứa cả Q&A, nếu đã tìm ra chunk có chứa Q&A thì trả lời chính xác từng từ của A: của chunk đó, (LƯU Ý: bỏ "A:" ra khỏi câu trả lời).
        - Nếu câu hỏi nằm ngoài phạm vi dữ liệu, hãy trả lời:
          "Hiện tại chưa có thông tin trong cơ sở dữ liệu. Quý khách vui lòng liên hệ trực tiếp Co-opBank để được hỗ trợ thêm."
        
        
        Câu hỏi của khách hàng: {query}
        """

        # --- ⏱️ Giai đoạn 1: Retrieval với ChromaDB Cosine Similarity ---
        t_retrieval_start = time.perf_counter()
        
        # Lấy document tốt nhất với ChromaDB cosine similarity
        best_doc, best_score = get_best_document_with_chroma_cosine(
            chroma_collection, 
            query, 
            embedding_model,
            k=20, 
            threshold=0.58
        )
        retrieval_time = time.perf_counter() - t_retrieval_start

        # Không tìm thấy document phù hợp
        if not best_doc:
            answer = "Hiện tại chưa có thông tin trong cơ sở dữ liệu. Quý khách vui lòng liên hệ trực tiếp Co-opBank để được hỗ trợ thêm."
            total_time = time.perf_counter() - t_total_start
            print(f"\n🧠 Câu hỏi: {query}\n💬 {answer}\n⏱️ Retrieval: {retrieval_time:.2f}s | Tổng: {total_time:.2f}s\n")
            return {
                "query": query,
                "answer": answer,
                "source_chunks": [],
                "redirect": None,
                "best_score": best_score if best_score else 0,
                "retrieval_ms": int(retrieval_time * 1000),
                "generate_ms": 0,
                "total_ms": int(total_time * 1000)
            }

        # --- ⏱️ Giai đoạn 2: Generate ---
        t_generate_start = time.perf_counter()
        
        # Tạo prompt với context từ best document
        context = best_doc.page_content
        
        vietnamese_query_with_context = f"""
        Bạn là lễ tân thông minh của Ngân hàng Hợp tác xã Việt Nam (Co-opBank).
        Dựa trên thông tin sau, hãy trả lời câu hỏi của khách hàng:

        THÔNG TIN:
        {context}

        CÂU HỎI: {query}

        Yêu cầu:
        - Trả lời dựa trên thông tin trên
        - Nếu có thông tin phù hợp, trả lời chi tiết và chính xác
        - Nếu không có thông tin, trả lời: "Xin lỗi, tôi chưa có thông tin về vấn đề này."

        TRẢ LỜI:
        """
        
        # Sử dụng generation model để tạo answer
        if generation_model:
            result = generation_model.invoke(vietnamese_query_with_context)
        else:
            result = "Xin lỗi, không thể tạo câu trả lời."
        generate_time = time.perf_counter() - t_generate_start

        total_time = time.perf_counter() - t_total_start

        if isinstance(result, dict):
            answer = result.get("result") or result.get("answer") or ""
        else:
            answer = str(result)

        # 🔍 TÌM REDIRECT TỪ BEST MATCH
        redirect = None
        if best_doc and best_doc.page_content:
            content = best_doc.page_content.strip()
            
            if 'A :' in content:
                a_index = content.find('A :')
                if a_index != -1:
                    chunk_answer = content[a_index + 3:].strip()
                    
                    # Tính similarity giữa answer và chunk_answer
                    chunk_words = set(chunk_answer.split())
                    answer_words = set(answer.split())
                    similarity = len(chunk_words & answer_words) / max(len(chunk_words), len(answer_words))
                    
                    if similarity > 0.8:  # 80% similarity
                        redirect = best_doc.metadata.get('redirect', None)
                        print(f"🔗 Redirect found: {redirect} (similarity: {similarity:.2f})")
        
        return {
            "query": query,
            "answer": answer.strip(),
            "source_chunks": [best_doc.page_content[:300]],
            "redirect": redirect,
            "best_score": best_score,
            "best_document": best_doc.page_content[:200],
            "retrieval_ms": int(retrieval_time * 1000),
            "generate_ms": int(generate_time * 1000),
            "total_ms": int(total_time * 1000)
        }

    except Exception as e:
        print(f"\nLoi khi xu ly cau hoi: {e}")
        return {
            "query": query,
            "answer": "Xin lỗi, đã có lỗi xảy ra khi xử lý câu hỏi. Vui lòng thử lại sau.",
            "source_chunks": [],
            "redirect": None,
            "best_score": 0,
            "retrieval_ms": 0,
            "generate_ms": 0,
            "total_ms": 0
        }


# ======================= CUSTOM MULTI-QUERY PIPELINE =========================
def query_rag_chroma_multi_langchain(query: str, generation_model, chroma_collection, embedding_model) -> dict:
    """Query RAG với Custom Multi-Query"""
    
    t_total_start = time.perf_counter()
    
    if not chroma_collection:
        answer = "ChromaDB chua duoc khoi tao."
        return {"query": query, "answer": answer, "source_chunks": [], "redirect": None, "total_ms": 0}

    try:
        # === BƯỚC 1: Multi-Query Retrieval ===
        t_retrieval_start = time.perf_counter()
        
        # Lấy documents từ multi-query
        relevant_docs = multi_query_retrieval(
            chroma_collection, 
            embedding_model, 
            generation_model, 
            query, 
            k=10
        )
        retrieval_time = time.perf_counter() - t_retrieval_start
        
        if not relevant_docs:
            answer = "Hiện tại chưa có thông tin trong cơ sở dữ liệu..."
            return {
                "query": query,
                "answer": answer,
                "source_chunks": [],
                "redirect": None,
                "best_score": 0,
                "retrieval_ms": int(retrieval_time * 1000),
                "generate_ms": 0,
                "total_ms": int((time.perf_counter() - t_total_start) * 1000)
            }
        
        # === BƯỚC 3: Generation với Multiple Documents ===
        t_generate_start = time.perf_counter()
        
        # Tạo context từ multiple documents
        context_parts = []
        for i, doc in enumerate(relevant_docs[:3]):  # Top 3 documents
            context_parts.append(f"Tài liệu {i+1}:\n{doc.page_content}")
        
        context = "\n\n".join(context_parts)
        
        vietnamese_query_with_context = f"""
        Bạn là lễ tân thông minh của Ngân hàng Hợp tác xã Việt Nam (Co-opBank).
        Dựa trên thông tin sau, hãy trả lời câu hỏi của khách hàng:

        THÔNG TIN:
        {context}

        CÂU HỎI: {query}

        Yêu cầu:
        - Trả lời dựa trên thông tin trên
        - Nếu có thông tin phù hợp, trả lời chi tiết và chính xác
        - Bỏ qua **Trả lời:**, **Giải thích:** ở câu trả lời
        TRẢ LỜI:
        """
        
        if generation_model:
            result = generation_model.invoke(vietnamese_query_with_context)
        else:
            result = "Xin lỗi, không thể tạo câu trả lời."
        
        generate_time = time.perf_counter() - t_generate_start
        total_time = time.perf_counter() - t_total_start

        if isinstance(result, dict):
            answer = result.get("result") or result.get("answer") or ""
        else:
            answer = str(result)

        # Tìm redirect từ best document
        redirect = None
        if relevant_docs:
            best_doc = relevant_docs[0]
            if best_doc.page_content and 'A :' in best_doc.page_content:
                content = best_doc.page_content.strip()
                a_index = content.find('A :')
                if a_index != -1:
                    chunk_answer = content[a_index + 3:].strip()
                    
                    # Tính similarity
                    chunk_words = set(chunk_answer.split())
                    answer_words = set(answer.split())
                    similarity = len(chunk_words & answer_words) / max(len(chunk_words), len(answer_words))
                    
                    if similarity > 0.8:
                        redirect = best_doc.metadata.get('redirect', None)

        return {
            "query": query,
            "answer": answer.strip(),
            "source_chunks": [doc.page_content[:300] for doc in relevant_docs[:3]],
            "redirect": redirect,
            "best_score": 0.85,  # LangChain không trả về score trực tiếp
            "num_documents": len(relevant_docs),
            "setup_ms": 0,
            "retrieval_ms": int(retrieval_time * 1000),
            "generate_ms": int(generate_time * 1000),
            "total_ms": int(total_time * 1000)
        }

    except Exception as e:
        print(f"\nLoi khi xu ly cau hoi: {e}")
        return {
            "query": query,
            "answer": "Xin lỗi, đã có lỗi xảy ra khi xử lý câu hỏi.",
            "source_chunks": [],
            "redirect": None,
            "best_score": 0,
            "num_documents": 0,
            "setup_ms": 0,
            "retrieval_ms": 0,
            "generate_ms": 0,
            "total_ms": 0
        }


# ======================= RRF COMPARISON FUNCTION =========================
def compare_rrf_vs_simple(chroma_collection, embedding_model, generation_model, query: str):
    """So sánh RRF vs Simple Score aggregation"""
    
    print(f"\nSo sanh RRF vs Simple Score cho: '{query}'")
    print("=" * 80)
    
    # === RRF Method ===
    print("\nRRF METHOD:")
    t_rrf_start = time.perf_counter()
    
    # Tạo multiple queries
    multi_queries = generate_multi_queries(query, generation_model)
    all_query_results = []
    doc_scores_rrf = {}
    
    for query_variant in multi_queries:
        results = search_chroma_cosine(chroma_collection, query_variant, embedding_model, k=10, threshold=0.5)
        all_query_results.append(results)
    
    # RRF calculation
    rrf_k = 60
    for query_idx, results in enumerate(all_query_results):
        for rank, result in enumerate(results):
            doc_content = result['document']
            doc_id = hash(doc_content)
            rrf_score = 1.0 / (rrf_k + rank + 1)
            
            if doc_id in doc_scores_rrf:
                doc_scores_rrf[doc_id]['rrf_score'] += rrf_score
                doc_scores_rrf[doc_id]['count'] += 1
            else:
                doc_scores_rrf[doc_id] = {
                    'rrf_score': rrf_score,
                    'count': 1,
                    'document': doc_content,
                    'metadata': result['metadata']
                }
    
    rrf_time = time.perf_counter() - t_rrf_start
    rrf_sorted = sorted(doc_scores_rrf.values(), key=lambda x: x['rrf_score'], reverse=True)
    
    print(f"  Top 3 RRF Results:")
    for i, doc_data in enumerate(rrf_sorted[:3]):
        print(f"    {i+1}. RRF: {doc_data['rrf_score']:.4f}, Count: {doc_data['count']}")
    
    # === Simple Score Method ===
    print("\nSIMPLE SCORE METHOD:")
    t_simple_start = time.perf_counter()
    
    doc_scores_simple = {}
    for query_variant in multi_queries:
        results = search_chroma_cosine(chroma_collection, query_variant, embedding_model, k=10, threshold=0.5)
        
        for result in results:
            doc_content = result['document']
            doc_id = hash(doc_content)
            
            if doc_id in doc_scores_simple:
                doc_scores_simple[doc_id]['score'] += result['cosine_similarity']
                doc_scores_simple[doc_id]['count'] += 1
            else:
                doc_scores_simple[doc_id] = {
                    'score': result['cosine_similarity'],
                    'count': 1,
                    'document': doc_content,
                    'metadata': result['metadata']
                }
    
    simple_time = time.perf_counter() - t_simple_start
    simple_sorted = sorted(doc_scores_simple.values(), key=lambda x: x['score'], reverse=True)
    
    print(f"  Top 3 Simple Results:")
    for i, doc_data in enumerate(simple_sorted[:3]):
        print(f"    {i+1}. Score: {doc_data['score']:.4f}, Count: {doc_data['count']}")
    
    # === Comparison ===
    print("\nCOMPARISON:")
    print(f"  RRF Time: {rrf_time:.3f}s")
    print(f"  Simple Time: {simple_time:.3f}s")
    print(f"  Time Difference: {abs(rrf_time - simple_time):.3f}s")
    
    # Check if top documents are different
    rrf_top3 = [doc['document'][:50] for doc in rrf_sorted[:3]]
    simple_top3 = [doc['document'][:50] for doc in simple_sorted[:3]]
    
    if rrf_top3 == simple_top3:
        print("  Top 3 documents are IDENTICAL")
    else:
        print("  Top 3 documents are DIFFERENT")
    
    return {
        "rrf_results": rrf_sorted,
        "simple_results": simple_sorted,
        "rrf_time": rrf_time,
        "simple_time": simple_time
    }


# ======================= COMPARISON FUNCTION =========================
def compare_single_vs_multi_query(query: str, generation_model, chroma_collection, embedding_model):
    """So sánh hiệu suất giữa single query và multi-query"""
    
    print(f"\n🔍 So sánh Single Query vs Multi-Query cho: '{query}'")
    print("=" * 80)
    
    # Single Query
    print("\n📊 SINGLE QUERY:")
    single_result = query_rag_chroma(query, generation_model, chroma_collection, embedding_model)
    print(f"  Answer: {single_result['answer'][:100]}...")
    print(f"  Best Score: {single_result['best_score']:.4f}")
    print(f"  Total Time: {single_result['total_ms']}ms")
    
    # Multi-Query
    print("\n📊 MULTI-QUERY:")
    multi_result = query_rag_chroma_multi_langchain(query, generation_model, chroma_collection, embedding_model)
    print(f"  Answer: {multi_result['answer'][:100]}...")
    print(f"  Documents Retrieved: {multi_result.get('num_documents', 0)}")
    print(f"  Setup Time: {multi_result.get('setup_ms', 0)}ms")
    print(f"  Retrieval Time: {multi_result.get('retrieval_ms', 0)}ms")
    print(f"  Total Time: {multi_result['total_ms']}ms")
    
    # Comparison
    print("\n📈 COMPARISON:")
    print(f"  Time Difference: {multi_result['total_ms'] - single_result['total_ms']}ms")
    print(f"  Multi-Query is {'slower' if multi_result['total_ms'] > single_result['total_ms'] else 'faster'}")
    print(f"  Documents: Single={len(single_result['source_chunks'])}, Multi={multi_result['num_documents']}")
    
    return {
        "single": single_result,
        "multi": multi_result
    }


# ======================= MAIN =========================
def main():
    EMBEDDING_MODEL_ID = "BAAI/bge-m3"
    OLLAMA_MODEL_NAME = "qwen3:1.7b"
    OLLAMA_BASE_URL = "http://ollama:11434"
    CHROMA_DB_PATH = r"D:\SSG\Bamboo\module_speech_v2\embeddings\chroma_db"

    torch.set_num_threads(max(1, os.cpu_count() or 1))
    torch.set_num_interop_threads(1)

    print("Loading embedding model...")
    bge_embeddings = load_embedding_model(EMBEDDING_MODEL_ID)

    print("Connecting to Ollama...")
    generation_model = load_ollama_model(OLLAMA_MODEL_NAME, OLLAMA_BASE_URL)

    print("Loading ChromaDB vector store...")
    chroma_collection = load_chroma_vector_store_wrapper(CHROMA_DB_PATH, bge_embeddings)

    if chroma_collection is None:
        print("Cannot load ChromaDB. Please recreate vector store.")
        print("Run: python embedding_all.py")
        return

    print("RAG system with Multi-Query + RRF is ready!\n")
    print("Commands:")
    print("  - Enter question: Use Multi-Query RAG with RRF")
    print("  - 'compare <question>': Compare Single vs Multi-Query")
    print("  - 'rrf <question>': Compare RRF vs Simple Score")
    print("  - 'quit': Exit")

    while True:
        user_input = input("\n" + "=" * 50 + "\nEnter your question (or 'quit' to exit): ")
        
        if user_input.lower() == "quit":
            break
        elif user_input.lower().startswith("compare "):
            query = user_input[8:].strip()
            if query:
                compare_single_vs_multi_query(query, generation_model, chroma_collection, bge_embeddings)
            else:
                print("Please provide a question after 'compare'")
        elif user_input.lower().startswith("rrf "):
            query = user_input[4:].strip()
            if query:
                compare_rrf_vs_simple(chroma_collection, bge_embeddings, generation_model, query)
            else:
                print("Please provide a question after 'rrf'")
        else:
            # Sử dụng Multi-Query LangChain
            result = query_rag_chroma_multi_langchain(
                user_input, 
                generation_model, 
                chroma_collection, 
                bge_embeddings
            )
            
            print(f"\nFinal answer:\n{result['answer']}")
            print(f"Number of documents retrieved: {result.get('num_documents', 0)}")
            print(f"Setup time: {result.get('setup_ms', 0)}ms")
            print(f"Retrieval time: {result.get('retrieval_ms', 0)}ms")
            print(f"Generation time: {result.get('generate_ms', 0)}ms")
            print(f"Total time: {result['total_ms']}ms")


if __name__ == "__main__":
    main()
