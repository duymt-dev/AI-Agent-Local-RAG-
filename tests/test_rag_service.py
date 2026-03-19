#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script cho RAGService - Interactive Mode
Chạy từ command line: python test_rag_service.py
Nhập câu hỏi và nhận kết quả realtime
Gõ 'quit', 'exit', hoặc 'q' để thoát
"""

import sys
import os

# Thêm thư mục gốc vào path để import modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.rag_service import get_rag_service
import time

def print_separator():
    """In dòng phân cách"""
    print("\n" + "-"*80 + "\n")

def interactive_test():
    """Test RAGService ở chế độ interactive - nhập câu hỏi realtime"""
    
    print("="*80)
    print("RAG SERVICE - INTERACTIVE TEST MODE")
    print("="*80)
    
    # Khởi tạo RAGService
    print("\n🔹 Đang khởi tạo RAGService...")
    try:
        rag_service = get_rag_service()
        print("✅ RAGService đã được khởi tạo")
    except Exception as e:
        print(f"❌ Lỗi khởi tạo RAGService: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Kiểm tra service có sẵn sàng không
    if not rag_service.is_available():
        print("⚠️ RAGService chưa sẵn sàng (thiếu collections)")
        print("   Vui lòng kiểm tra ChromaDB collections đã được tạo chưa")
        return
    
    print("✅ RAGService sẵn sàng")
    print_separator()
    
    print("💡 Hướng dẫn:")
    print("   - Nhập câu hỏi và nhấn Enter để test")
    print("   - Gõ 'quit', 'exit', hoặc 'q' để thoát")
    print("   - Gõ 'reload' để reload collections")
    print_separator()
    
    question_count = 0
    session_id = "interactive_test_session"
    
    while True:
        try:
            # Nhập câu hỏi
            question = input("❓ Câu hỏi: ").strip()
            
            # Kiểm tra lệnh thoát
            if question.lower() in ['quit', 'exit', 'q', '']:
                print("\n👋 Tạm biệt!")
                break
            
            # Kiểm tra lệnh reload
            if question.lower() == 'reload':
                print("\n🔄 Đang reload collections...")
                try:
                    rag_service.reload_collections()
                    print("✅ Đã reload collections thành công")
                except Exception as e:
                    print(f"❌ Lỗi khi reload: {e}")
                print_separator()
                continue
            
            if not question:
                continue
            
            question_count += 1
            print(f"\n📝 Câu hỏi #{question_count}: {question}")
            print("-" * 80)
            
            # Xử lý câu hỏi
            start_time = time.time()
            result = rag_service.ask_question(question, session_id=session_id)
            elapsed_time = time.time() - start_time
            
            # Hiển thị kết quả
            print(f"⏱️  Thời gian: {elapsed_time:.2f}s")
            print(f"\n📄 Câu trả lời:")
            print(f"   {result.get('answer', 'N/A')}")
            
            if result.get('redirect'):
                print(f"\n🔗 Redirect: {result.get('redirect')}")
            
            if result.get('audio_file'):
                print(f"🔊 Audio: {result.get('audio_file')}")
            
            print_separator()
            
        except KeyboardInterrupt:
            print("\n\n👋 Đã dừng (Ctrl+C)")
            break
        except EOFError:
            print("\n\n👋 Tạm biệt!")
            break
        except Exception as e:
            print(f"\n❌ Lỗi: {e}")
            import traceback
            traceback.print_exc()
            print_separator()

def test_single_question():
    """Test với 1 câu hỏi từ command line"""
    if len(sys.argv) < 2:
        print("Usage: python test_rag_service.py <question>")
        print("Example: python test_rag_service.py 'Co-opBank là gì?'")
        return
    
    question = " ".join(sys.argv[1:])
    
    print("="*80)
    print("TEST RAG SERVICE - SINGLE QUESTION")
    print("="*80)
    print(f"\n❓ Câu hỏi: {question}\n")
    
    try:
        rag_service = get_rag_service()
        
        if not rag_service.is_available():
            print("⚠️ RAGService chưa sẵn sàng (thiếu collections)")
            return
        
        start_time = time.time()
        result = rag_service.ask_question(question, session_id="single_cli_session")
        elapsed_time = time.time() - start_time
        
        print("-" * 80)
        print(f"⏱️  Thời gian xử lý: {elapsed_time:.2f}s")
        print(f"📄 Câu trả lời:")
        print(f"\n{result.get('answer', 'N/A')}\n")
        
        if result.get('redirect'):
            print(f"🔗 Redirect: {result.get('redirect')}")
        
        if result.get('audio_file'):
            print(f"🔊 Audio file: {result.get('audio_file')}")
        
        print("\n" + "="*80)
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Nếu có argument, test 1 câu hỏi
    if len(sys.argv) > 1:
        test_single_question()
    else:
        # Nếu không có argument, chạy interactive mode
        interactive_test()

