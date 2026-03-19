import sys
import time
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from services.rag_service import get_rag_service  # noqa: E402


INPUT_PATH = Path("embeddings/Question_coopBank_generated.xlsx")
OUTPUT_PATH = Path("embeddings/Question_coopBank_results.xlsx")


def main():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_PATH}")

    df = pd.read_excel(INPUT_PATH)
    if "Câu hỏi" not in df.columns or "Trả lời" not in df.columns:
        raise ValueError("Input sheet must contain 'Câu hỏi' and 'Trả lời' columns")

    rag = get_rag_service()
    records = []

    for idx, row in df.iterrows():
        question = str(row["Câu hỏi"]).strip()
        expected_answer = str(row["Trả lời"]).strip()

        if not question:
            continue

        session_id = f"batch_{idx}"
        start = time.time()
        result = rag.ask_question(question=question, session_id=session_id) or {}
        duration = time.time() - start

        ai_answer = str(result.get("answer", "")).strip()
        records.append(
            {
                "Câu hỏi": question,
                "Trả lời mong đợi": expected_answer,
                "Trả lời AI": ai_answer,
                "Thời gian (s)": round(duration, 2),
            }
        )

    output_df = pd.DataFrame(records)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    output_df.to_excel(OUTPUT_PATH, index=False)
    print(f"Wrote {len(output_df)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

