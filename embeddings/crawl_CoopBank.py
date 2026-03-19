# import requests
# from bs4 import BeautifulSoup
# import os
# from urllib.parse import urlparse

# os.makedirs("pages_text", exist_ok=True)

# with open("D:/SSG/OCR_CardVisit/New folder/Co-opBank - urls.txt", "r", encoding="utf-8") as f:
#     urls = [line.strip() for line in f if line.strip()]

# for i, url in enumerate(urls, start=1):
#     try:
#         print(f"🔹 Đang xử lý: {url}")
#         response = requests.get(url, timeout=15, headers={
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
#         })
#         response.encoding = response.apparent_encoding or "utf-8"
#         soup = BeautifulSoup(response.text, "html.parser")

#         for tag in soup(["script", "style", "header", "footer", "nav", "aside"]):
#             tag.decompose()

#         candidates = [
#             soup.find("div", class_="content row"),
#             soup.find("article"),
#             soup.find("main"),
#             soup.find("div", id="content"),
#             soup.find("div", class_="post-content"),
#             soup.find("div", class_="entry-content"),
#         ]

#         content_div = next((c for c in candidates if c), soup.body)

#         text = content_div.get_text(separator="\n", strip=True) if content_div else soup.get_text(separator="\n", strip=True)

#         clean_lines = [line for line in text.split("\n") if line.strip()]
#         text = "\n".join(clean_lines)

#         parsed = urlparse(url)
#         path = parsed.path.strip("/") or "index"
#         safe_name = path.replace("/", "_").replace("?", "_").replace("=", "_")
#         filename = f"pages_text/{safe_name}.txt"

#         with open(filename, "w", encoding="utf-8") as f_out:
#             f_out.write(text)

#         print(f"✅ Đã lưu: {filename} ({len(text.splitlines())} dòng)")

#     except Exception as e:
#         print(f"❌ Lỗi với {url}: {e}")


import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from time import sleep

# === CONFIG ===
INPUT_FILE = "embeddings\Co-opBank - urls.txt"
OUTPUT_DIR = "embeddings\source_documents"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === HEADERS GIẢ LẬP TRÌNH DUYỆT ===
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36"
}

# === ĐỌC DANH SÁCH URL ===
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    urls = [line.strip() for line in f if line.strip()]

# === CRAWL TOÀN BỘ ===
for i, url in enumerate(urls, start=1):
    try:
        print(f"🔹 [{i}/{len(urls)}] Đang xử lý: {url}")
        r = requests.get(url, headers=HEADERS, timeout=20)
        r.encoding = r.apparent_encoding or "utf-8"

        soup = BeautifulSoup(r.text, "html.parser")
        containers = soup.select("div.content.row")

        if not containers:
            print(f"⚠️ Không tìm thấy div.content.row: {url}")
            continue

        collected_lines = []
        for container in containers:
            raw_text = container.get_text(separator="\n", strip=True)
            clean_lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
            collected_lines.extend(clean_lines)

        text = "\n".join(collected_lines)

        if not text.strip():
            print(f"⚠️ div.content.row trống nội dung: {url}")
            continue

        parsed = urlparse(url)
        filename = f"{parsed.path.strip('/').replace('/', '_') or 'index'}.txt"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # GHI FILE
        with open(filepath, "w", encoding="utf-8") as f_out:
            f_out.write(f"URL: {url}\n\n{text}")

        print(f"✅ Đã lưu: {filepath} ({len(text.splitlines())} dòng)")
        sleep(1)  # nghỉ nhẹ tránh bị chặn IP

    except Exception as e:
        print(f"❌ Lỗi khi xử lý {url}: {e}")

