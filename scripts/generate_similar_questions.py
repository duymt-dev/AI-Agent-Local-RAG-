import random
import re
from pathlib import Path

import pandas as pd


INPUT_FILE = Path("embeddings/Question_coopBank_generated.xlsx")
OUTPUT_FILE = Path("embeddings/Question_coopBank_similar.xlsx")

random.seed(42)


SYNONYM_PATTERNS = [
    (re.compile(r"\btôi muốn\b", re.IGNORECASE), ["Xin cho biết", "Tôi cần hỏi", "Cho tôi biết", "Mong được tư vấn"]),
    (re.compile(r"\btôi cần\b", re.IGNORECASE), ["Xin được", "Tôi đang cần", "Nhờ hỗ trợ", "Mong được hướng dẫn"]),
    (re.compile(r"\btôi có thể\b", re.IGNORECASE), ["Liệu tôi có thể", "Có cách nào để tôi", "Tôi muốn biết liệu có thể"]),
    (re.compile(r"\blàm thế nào\b", re.IGNORECASE), ["cần làm gì", "bằng cách nào", "như thế nào"]),
    (re.compile(r"\bở đâu\b", re.IGNORECASE), ["nằm tại đâu", "vị trí nào", "ở chỗ nào"]),
    (re.compile(r"\bbao nhiêu\b", re.IGNORECASE), ["mức nào", "là bao nhiêu", "tối đa bao nhiêu"]),
    (re.compile(r"\bnhư thế nào\b", re.IGNORECASE), ["ra sao", "theo cách nào", "chi tiết thế nào"]),
    (re.compile(r"\bthế nào\b", re.IGNORECASE), ["ra sao", "cụ thể ra sao", "chi tiết thế nào"]),
]

PREFIX_CHOICES = [
    "Xin vui lòng cho tôi biết",
    "Nhờ Co-opBank tư vấn giúp",
    "Mong được hướng dẫn",
    "Xin hỏi",
]

SUFFIX_CHOICES = [
    "được không?",
    "chi tiết giúp tôi với?",
    "ạ?",
    "được chứ?",
]


def apply_synonyms(text: str) -> str:
    result = text
    for pattern, replacements in SYNONYM_PATTERNS:
        if pattern.search(result):
            result = pattern.sub(random.choice(replacements), result, count=1)
    return result


def restructure_where_question(text: str) -> str:
    match = re.search(r"^(.*?)(ở đâu|nằm ở đâu|vị trí nào)(.*)\??$", text, re.IGNORECASE)
    if not match:
        return text
    before, where_part, after = match.groups()
    before = before.strip(",. ")
    after = after.strip()
    if not after:
        return text
    return f"{where_part.capitalize()} {after} thì {before.lower()}?"


def restructure_how_question(text: str) -> str:
    match = re.search(r"^(.*?)(làm thế nào|cần làm gì|bằng cách nào|như thế nào)(.*)\??$", text, re.IGNORECASE)
    if not match:
        return text
    before, how_part, after = match.groups()
    before = before.strip(",. ")
    after = after.strip()
    if not after:
        return text
    return f"Có thể hướng dẫn {before.lower()} {after} {how_part.strip()} không?"


def ensure_question_mark(text: str) -> str:
    stripped = text.strip()
    if not stripped.endswith("?"):
        stripped += "?"
    return stripped


def add_optional_prefix_suffix(text: str) -> str:
    result = text.strip()
    if random.random() < 0.3:
        prefix = random.choice(PREFIX_CHOICES)
        result = f"{prefix} {result}"
    if random.random() < 0.3:
        suffix = random.choice(SUFFIX_CHOICES)
        result = re.sub(r"\?+$", "", result).strip()
        result = f"{result} {suffix}"
    return ensure_question_mark(result)


def paraphrase_question(question: str) -> str:
    text = question.strip()
    text = apply_synonyms(text)

    if re.search(r"\bở đâu\b", question, re.IGNORECASE):
        text = restructure_where_question(text)
    elif re.search(r"(làm thế nào|cần làm gì|bằng cách nào|như thế nào)", question, re.IGNORECASE):
        text = restructure_how_question(text)

    text = add_optional_prefix_suffix(text)
    if text.lower() == question.strip().lower():
        text = f"{random.choice(PREFIX_CHOICES)} {text}"
        text = ensure_question_mark(text)
    return text


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Không tìm thấy file đầu vào: {INPUT_FILE}")

    df = pd.read_excel(INPUT_FILE)
    if "Câu hỏi" not in df.columns:
        raise ValueError("File đầu vào phải có cột 'Câu hỏi'")

    similar_questions = []
    for question in df["Câu hỏi"].astype(str):
        similar_questions.append(paraphrase_question(question))

    output_df = pd.DataFrame(
        {
            "Câu hỏi gốc": df["Câu hỏi"],
            "Câu hỏi tương tự": similar_questions,
        }
    )
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    output_df.to_excel(OUTPUT_FILE, index=False)
    print(f"Generated {len(output_df)} similar questions at {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

