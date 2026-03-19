from services.rag_service import normalize_answer_for_tts


def test_normalize_expands_abbreviations_and_symbols():
    raw = "QTDND cần NHNN hỗ trợ & triển khai CF-eBank cho DN."
    result = normalize_answer_for_tts(raw)

    assert "Quỹ tín dụng nhân dân" in result
    assert "Ngân hàng Nhà nước" in result
    assert "CF eBank" in result
    assert "doanh nghiệp" in result
    assert "&" not in result


def test_normalize_removes_bullets_and_extra_spaces():
    raw = "• Ưu đãi cấp cho CN Hà Nội.\n• Lãi suất giữ nguyên."
    result = normalize_answer_for_tts(raw)

    assert "chi nhánh Hà Nội." in result
    assert "•" not in result
    assert "  " not in result


def test_normalize_removes_asterisks():
    raw = "* Ưu đãi đặc biệt * lãi suất * không thay đổi"
    result = normalize_answer_for_tts(raw)

    assert "*" not in result
    assert "Ưu đãi đặc biệt" in result

