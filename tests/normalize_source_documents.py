import os
import re

SRC_DIR = "embeddings/source_documents"
OUT_DIR = "embeddings/source_documents_normalized"

os.makedirs(OUT_DIR, exist_ok=True)


def is_heading(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False

    if re.match(r"^[IVXLCM]+\.", stripped):
        return True

    has_alpha = any(ch.isalpha() for ch in stripped)
    has_lower = any(ch.islower() for ch in stripped)
    return has_alpha and not has_lower


def normalize_file(src_path: str, dst_path: str, title: str) -> None:
    with open(src_path, "r", encoding="utf-8") as f_in:
        lines = [ln.rstrip("\n") for ln in f_in]

    output = [f"# {title}", ""]
    section_open = False

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            if output and output[-1] != "":
                output.append("")
            continue

        if is_heading(stripped):
            if section_open:
                while output and output[-1] == "":
                    output.pop()
                output.append("---")
                output.append("")
            output.append(f"## {stripped}")
            output.append("")
            section_open = True
        else:
            output.append(stripped)
            output.append("")
            section_open = True

    if section_open:
        while output and output[-1] == "":
            output.pop()
        output.append("---")
        output.append("")

    output_text = "\n".join(output) + "\n"

    with open(dst_path, "w", encoding="utf-8") as f_out:
        f_out.write(output_text)


def main() -> None:
    for name in os.listdir(SRC_DIR):
        if not name.endswith(".txt"):
            continue

        src = os.path.join(SRC_DIR, name)
        dst = os.path.join(OUT_DIR, name)

        if name == "coopbank-general.txt":
            with open(src, "r", encoding="utf-8") as f_in, open(dst, "w", encoding="utf-8") as f_out:
                f_out.write(f_in.read())
            continue

        title = os.path.splitext(name)[0].replace("_", " ")
        normalize_file(src, dst, title)

    print(f"Đã chuẩn hóa xong {OUT_DIR}")


if __name__ == "__main__":
    main()

