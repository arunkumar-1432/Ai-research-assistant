import io
import re
import fitz


def split_chunks(text, max_words=180, overlap=35):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end == len(words):
            break
        start = max(end - overlap, start + 1)
    return chunks

def extract_pdf(data, filename="uploaded.pdf"):
    doc = fitz.open(stream=data, filetype="pdf")
    page_texts = []
    chunks = []
    for page_no, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        page_texts.append(text)
        for chunk in split_chunks(text):
            chunks.append({"file": filename, "page": page_no, "text": chunk})
    full_text = "\n\n".join(page_texts)
    status = "Text extracted" if full_text.strip() else "No embedded text found — OCR is not enabled in this starter."
    return {"text": full_text, "pages": len(doc), "chunks": chunks, "status": status}
