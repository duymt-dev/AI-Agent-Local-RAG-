from flask import request, jsonify, Response, stream_with_context
from services.rag_service import get_rag_service
from services.chat_service import ChatService
from services.tts_service import TTSService
from utils.debug_logger import log, log_function_call, log_function_result, log_api_call
import json
import asyncio

class ChatController:
    def __init__(self):
        log_function_call("ChatController.__init__")
        self.rag_service = get_rag_service()  # Sử dụng singleton instance
        self.chat_service = ChatService()
        self.tts_service = TTSService()
        log("ChatController initialized with RAG, Chat and TTS services")
        log_function_result("ChatController.__init__", "ChatController instance created")
    
    def ask(self):
        log_function_call("ChatController.ask")
        data = request.get_json()
        question = data.get("question", "")
        session_id = data.get("session_id")
        log(f"Received question: {question[:100]}...")
        
        # Check if RAG service is available
        log("Checking RAG service availability")
        if not self.rag_service.is_available():
            log("RAG service is not available", 'ERROR')
            error_response = {
                "error": "RAG service is not available. Please check vector store and Ollama service."
            }
            log_function_result("ChatController.ask", error="RAG service unavailable")
            return jsonify(error_response), 500
        
        log("RAG service is available, processing question")
        result = self.rag_service.ask_question(question, session_id=session_id)
        answer = result["answer"]
        redirect = result["redirect"]
        log(f"Received answer: {answer[:100]}...")
        log(f"Received redirect: {redirect}")
        
        log("Adding chat entry to history")
        chat_entry = self.chat_service.add_chat_entry(question, answer)
        
        response = {
            "answer": answer, 
            "redirect": redirect,
            "chat_id": chat_entry["id"]
        }
        log(f"Returning response with chat_id: {chat_entry['id']}")
        log_function_result("ChatController.ask", response)
        return jsonify(response)
    
    def get_chat_history(self):
        log_function_call("ChatController.get_chat_history")
        history = self.chat_service.get_chat_history()
        log(f"Retrieved {len(history)} chat history entries")
        response = {"history": history}
        log_function_result("ChatController.get_chat_history", f"Returning {len(history)} entries")
        return jsonify(response)
    
    def ask_stream(self):
        log_function_call("ChatController.ask_stream")
        data = request.get_json()
        question = data.get("question", "")
        log(f"Received streaming question: {question[:100]}...")
        
        # Check if RAG service is available
        log("Checking RAG service availability for streaming")
        if not self.rag_service.is_available():
            log("RAG service is not available for streaming", 'ERROR')
            error_response = {
                "error": "RAG service is not available. Please check vector store and Ollama service."
            }
            log_function_result("ChatController.ask_stream", error="RAG service unavailable")
            return jsonify(error_response), 500
        
        def generate_stream():
            log("Starting streaming response generation")
            full_answer = ""
            chat_id = None
            chunk_count = 0
            
            print(f"\n🚀 [STREAMING] Starting stream for question: {question[:50]}...")
            
            try:
                for chunk in self.rag_service.ask_question_stream(question):
                    if chunk:
                        chunk_count += 1
                        full_answer += chunk
                        
                        # Display streaming progress on terminal
                        
                        # Send chunk as Server-Sent Events
                        yield f"data: {json.dumps({'chunk': chunk, 'type': 'chunk'})}\n\n"
                
                # After streaming is complete, add to chat history
                if full_answer.strip():
                    log(f"Streaming completed: {chunk_count} chunks, answer length: {len(full_answer)}")
                    
                    # Get redirect and filtered_answer from RAG service
                    redirect, filtered_answer = self.rag_service.get_last_streaming_result()
                    
                    log("Adding completed streaming answer to chat history")
                    chat_entry = self.chat_service.add_chat_entry(question, full_answer.strip())
                    chat_id = chat_entry["id"]
                    
                    # Generate MP3 file synchronously using filtered answer
                    try:
                        print(f"🎵 [TTS DEBUG] Starting TTS generation for: {filtered_answer[:50]}...")
                        log("Generating MP3 file for streaming answer (filtered)")
                        mp3_url = self.tts_service.generate_speech(filtered_answer)
                        if mp3_url:
                            print(f"🎵 [TTS SUCCESS] MP3 URL: {mp3_url}")
                            log(f"MP3 file generated successfully: {mp3_url}")
                        else:
                            print("🎵 [TTS WARNING] Failed to generate MP3 file")
                            log("Failed to generate MP3 file", 'WARNING')
                    except Exception as e:
                        print(f"🎵 [TTS ERROR] {str(e)}")
                        log(f"Error generating MP3 file: {str(e)}", 'ERROR')
                        mp3_url = None
                    
                    # Send completion signal with MP3 URL and redirect
                    log("Sending completion signal to frontend")
                    yield f"data: {json.dumps({'type': 'complete', 'chat_id': chat_id, 'full_answer': full_answer.strip(), 'mp3_url': mp3_url, 'redirect': redirect})}\n\n"
                else:
                    log("No answer generated from streaming", 'WARNING')
                    yield f"data: {json.dumps({'type': 'error', 'message': 'Không thể tạo câu trả lời'})}\n\n"
                    
            except Exception as e:
                log(f"Streaming error: {str(e)}", 'ERROR')
                yield f"data: {json.dumps({'type': 'error', 'message': 'Lỗi khi xử lý câu hỏi'})}\n\n"
        
        log("Returning streaming response")
        log_function_result("ChatController.ask_stream", "Streaming response initiated")
        return Response(
            stream_with_context(generate_stream()),
            mimetype='text/plain',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Content-Type': 'text/plain; charset=utf-8'
            }
        )
    
    def clear_history(self):
        log_function_call("ChatController.clear_history")
        self.chat_service.clear_chat_history()
        log("Chat history cleared successfully")
        response = {"message": "Lịch sử đã được xóa"}
        log_function_result("ChatController.clear_history", response)
        return jsonify(response)
