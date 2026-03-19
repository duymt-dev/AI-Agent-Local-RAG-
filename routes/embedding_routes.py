from flask import Blueprint, jsonify, request
from embeddings.embedding_all import create_separate_collections
from services.rag_service import get_rag_service, reload_rag_service

embedding_bp = Blueprint('embedding', __name__)


@embedding_bp.route("/api/embeddings/rebuild", methods=["GET"])
def rebuild_embeddings():
    """
    Rebuild 2 collections from current text sources:
      - template-qa from embeddings/Question_coopBank.txt
      - template-gen from embeddings/source_documents

    Query params:
      - refresh_audio: true|false (default true) → build QA audio cache
      - gen_audio: true|false (default false) → optionally build GEN audio cache
      - gen_limit: int (default 50) → max gen chunks to voice
      - gen_chars: int (default 220) → max chars per gen audio
    """
    try:
        refresh_audio = request.args.get('refresh_audio', 'true').lower() == 'true'
        gen_audio = request.args.get('gen_audio', 'false').lower() == 'true'
        gen_limit = int(request.args.get('gen_limit', '50'))
        gen_chars = int(request.args.get('gen_chars', '220'))

        # Rebuild Chroma collections from files
        create_separate_collections()

        # Reload collections trong singleton RAGService instance
        # Điều này đảm bảo tất cả controllers đang dùng instance này sẽ nhận collections mới
        reload_rag_service()

        # Get singleton instance để xử lý audio cache
        rag = get_rag_service()

        qa_audio_count = None
        gen_audio_count = None

        if refresh_audio and rag.qa_collection:
            # QA audio cache is auto-created trong reload_collections()
            # Force re-create để đảm bảo content mới có audio
            rag._create_audio_cache()
            qa_audio_count = len(getattr(rag, 'audio_cache', {}) or {})

        if gen_audio and rag.gen_collection:
            try:
                gen_audio_count = rag.create_audio_cache_for_gen(max_items=gen_limit, max_chars=gen_chars)
            except Exception:
                gen_audio_count = 0

        return jsonify({
            "success": True,
            "message": "Embeddings rebuilt successfully. All RAGService instances have been reloaded with new collections.",
            "collections": ["template-qa", "template-gen"],
            "refresh_audio": refresh_audio,
            "gen_audio": gen_audio,
            "qa_audio_count": qa_audio_count,
            "gen_audio_count": gen_audio_count
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500









