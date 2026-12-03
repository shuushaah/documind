from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import CHROMA_DIR, EMBEDDING_MODEL, TOP_K


def get_vectorstore():
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)


def retrieve(question, k=TOP_K):
    return get_vectorstore().similarity_search(question, k=k)


if __name__ == "__main__":
    q = "Who approves remote work requests?"
    for i, d in enumerate(retrieve(q), 1):
        print(f"--- {i} | {d.metadata.get('source')} | page {d.metadata.get('page')}")
        print(" ".join(d.page_content[:300].split()))
