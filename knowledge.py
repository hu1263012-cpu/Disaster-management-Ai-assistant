import os
from pypdf import PdfReader
from docx import Document

UPLOAD_DIR = "uploaded_data"

os.makedirs(UPLOAD_DIR, exist_ok=True)


def extract_text(file_path):
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension == ".docx":
        document = Document(file_path)
        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif extension == ".txt":
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    raise ValueError("Unsupported document format")


def save_uploaded_file(uploaded_file):
    allowed = (".pdf", ".docx", ".txt")

    filename = os.path.basename(uploaded_file.name)

    if not filename.lower().endswith(allowed):
        raise ValueError("Only PDF, DOCX and TXT files are allowed.")

    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getvalue())

    return file_path


def get_all_documents():
    documents = []

    for filename in os.listdir(UPLOAD_DIR):
        path = os.path.join(UPLOAD_DIR, filename)

        try:
            text = extract_text(path)

            if text.strip():
                documents.append({
                    "name": filename,
                    "text": text
                })

        except Exception as error:
            print(f"Could not read {filename}: {error}")

    return documents


def split_text(text, chunk_size=1500, overlap=200):
    if chunk_size <= overlap or overlap < 0:
        raise ValueError("Invalid chunk size or overlap.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


def retrieve_information(question, limit=4):
    documents = get_all_documents()

    question_words = set(
        question.lower().split()
    )

    results = []

    for document in documents:
        chunks = split_text(document["text"])

        for chunk in chunks:
            chunk_words = set(chunk.lower().split())

            score = len(question_words.intersection(chunk_words))

            if score > 0:
                results.append({
                    "score": score,
                    "name": document["name"],
                    "text": chunk
                })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected = results[:limit]

    context = "\n\n".join(
        f"Source: {item['name']}\n{item['text']}"
        for item in selected
    )

    return context