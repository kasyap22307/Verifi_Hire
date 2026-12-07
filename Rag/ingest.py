
from pathlib import Path
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"
CHROMA_DIR = BASE_DIR / "chromadb"

COLLECTION_NAME = "verifihire_knowledge"

# --------------------------------------------------
# LOAD EMBEDDING MODEL
# --------------------------------------------------

print("Loading embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded successfully.")

# --------------------------------------------------
# READ DOCUMENTS
# --------------------------------------------------

def read_document(file_path):

    text = ""

    if file_path.suffix.lower() == ".pdf":

        reader = PdfReader(str(file_path))

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    elif file_path.suffix.lower() == ".txt":

        text = file_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    return text


# --------------------------------------------------
# SPLIT TEXT INTO CHUNKS
# --------------------------------------------------

def split_text(text, chunk_size=1000, overlap=150):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# --------------------------------------------------
# MAIN INGESTION
# --------------------------------------------------

def ingest_documents():

    if not DOCUMENTS_DIR.exists():
        print("Documents folder not found!")
        return

    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    all_ids = []
    all_documents = []
    all_metadatas = []

    files = [
        file for file in DOCUMENTS_DIR.iterdir()
        if file.suffix.lower() in [".pdf", ".txt"]
    ]

    if not files:
        print("No PDF or TXT documents found!")
        return

    for file_path in files:

        print(f"\nReading: {file_path.name}")

        text = read_document(file_path)

        if not text.strip():
            print("No readable text found. Skipping.")
            continue

        chunks = split_text(text)

        print(f"Chunks created: {len(chunks)}")

        for index, chunk in enumerate(chunks):

            chunk_id = f"{file_path.stem}_{index}"

            all_ids.append(chunk_id)
            all_documents.append(chunk)

            all_metadatas.append({
                "source": file_path.name,
                "chunk": index
            })

    if not all_documents:
        print("No text chunks available.")
        return

    # Remove old records from these source files before re-ingestion.
    # This prevents duplicate chunks when the script is run again.

    existing = collection.get(include=["metadatas"])

    source_names = {file.name for file in files}

    old_ids = [
        record_id
        for record_id, metadata in zip(
            existing["ids"], existing["metadatas"]
        )
        if metadata and metadata.get("source") in source_names
    ]

    if old_ids:
        collection.delete(ids=old_ids)

    print("\nGenerating embeddings...")

    embeddings = embedding_model.encode(
        all_documents,
        show_progress_bar=True
    ).tolist()

    collection.add(
        ids=all_ids,
        documents=all_documents,
        embeddings=embeddings,
        metadatas=all_metadatas
    )

    print("\n====================================")
    print("DOCUMENT INGESTION COMPLETED")
    print("====================================")
    print("Documents processed:", len(files))
    print("Chunks stored:", len(all_documents))
    print("Total chunks in database:", collection.count())


if __name__ == "__main__":
    ingest_documents()
