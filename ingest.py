import shutil
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from config import (
    DATA_DIR, CHROMA_DIR, EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP,
)


def load_pdfs(data_dir):
    docs = []
    for pdf in Path(data_dir).glob("*.pdf"):
        pages = PyPDFLoader(str(pdf)).load()
        print(f"Loaded {pdf.name}: {len(pages)} pages")
        docs.extend(pages)
    return docs


def split_docs(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    return splitter.split_documents(docs)


def build_vector_db(chunks):
    # Rebuild from scratch so re-running doesn't create duplicates
    if Path(CHROMA_DIR).exists():
        shutil.rmtree(CHROMA_DIR)
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma.from_documents(
        chunks, embeddings, persist_directory=CHROMA_DIR
    )


if __name__ == "__main__":
    docs = load_pdfs(DATA_DIR)
    chunks = split_docs(docs)
    print(f"Split into {len(chunks)} chunks")
    build_vector_db(chunks)
    print(f"Vector DB saved to {CHROMA_DIR}/")