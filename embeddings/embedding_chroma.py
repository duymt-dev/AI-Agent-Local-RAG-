import os
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

def create_chroma_vector_store(documents, embedding_model, save_path="embeddings/chroma_db", collection_name="documents"):
    """Tạo ChromaDB với cosine similarity."""
    
    print(f"Creating ChromaDB vector store '{collection_name}' with cosine similarity...")
    
    # Tạo ChromaDB client với API mới
    client = chromadb.PersistentClient(path=save_path)
    
    # XÓA COLLECTION CŨ NẾU ĐÃ TỒN TẠI (tránh nhầm lẫn)
    try:
        existing_collection = client.get_collection(collection_name)
        print(f"Collection '{collection_name}' already exists, deleting old collection...")
        client.delete_collection(collection_name)
        print(f"Old collection '{collection_name}' deleted successfully")
    except Exception as e:
        # Collection chưa tồn tại, không cần xóa
        if "does not exist" not in str(e).lower() and "not found" not in str(e).lower():
            print(f"Warning: Could not check/delete existing collection: {e}")
    
    # Tạo collection mới với cosine similarity
    print(f"Creating new collection '{collection_name}'...")
    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}  # ← Cosine similarity
    )
    
    # Tạo embeddings
    print("Creating embeddings...")
    texts = [doc.page_content for doc in documents]
    embeddings = embedding_model.embed_documents(texts)
    
    # Thêm vào collection
    print("Saving to ChromaDB...")
    
    # Xử lý metadata để tránh lỗi None
    processed_metadatas = []
    for doc in documents:
        metadata = doc.metadata.copy() if doc.metadata else {}
        # Đảm bảo tất cả values không phải None
        for key, value in metadata.items():
            if value is None:
                metadata[key] = ""
        processed_metadatas.append(metadata)
    
    collection.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=processed_metadatas,
        ids=[f"doc_{i}" for i in range(len(documents))]
    )
    
    print(f"ChromaDB vector store '{collection_name}' created at: {save_path}")
    return collection

def load_chroma_vector_store(embedding_model, load_path="embeddings/chroma_db", collection_name="documents"):
    """Load ChromaDB vector store."""
    try:
        # Sử dụng API mới của ChromaDB
        client = chromadb.PersistentClient(path=load_path)
        
        collection = client.get_collection(collection_name)
        return collection
    except Exception as e:
        print(f"Error loading ChromaDB collection '{collection_name}': {e}")
        return None

def search_chroma_cosine(collection, query, embedding_model, k=20, threshold=0.5):
    """Tìm kiếm với ChromaDB cosine similarity."""
    
    # Lấy query embedding
    query_embedding = embedding_model.embed_query(query)
    
    # Tìm kiếm
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    # Filter theo threshold và sắp xếp theo score (cao nhất trước)
    filtered_results = []
    for i, (doc, score, metadata) in enumerate(zip(
        results['documents'][0], 
        results['distances'][0], 
        results['metadatas'][0]
    )):
        # Convert distance to cosine similarity
        cosine_similarity = 1 - score
        if cosine_similarity > threshold:  # Filter by cosine similarity
            filtered_results.append({
                'document': doc,
                'cosine_similarity': cosine_similarity,
                'metadata': metadata
            })
    
    # Sắp xếp theo cosine similarity (cao nhất trước)
    filtered_results.sort(key=lambda x: x['cosine_similarity'], reverse=True)
    
    return filtered_results
