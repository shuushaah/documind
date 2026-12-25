import os

import pytest
from langchain_core.documents import Document
from ingest import split_docs
from retriever import retrieve
from config import CHUNK_SIZE, TOP_K


def test_chunking_respects_size_and_metadata():
    sample_text = "Remote work policy details. " * 100  # ~2800 chars
    docs = [Document(page_content=sample_text, metadata={"source": "policy.pdf", "page": 1})]
    chunks = split_docs(docs)

    assert len(chunks) > 1
    assert all(len(c.page_content) <= CHUNK_SIZE for c in chunks)
    assert all(c.metadata["source"] == "policy.pdf" for c in chunks)


@pytest.mark.skipif(os.getenv("GOOGLE_API_KEY") == "test-key", reason="needs a real API key")
def test_retrieval_returns_relevant_chunks():
    results = retrieve("Who approves remote work requests?")
    assert 0 < len(results) <= TOP_K
    combined_text = " ".join(doc.page_content.lower() for doc in results)
    assert "remote" in combined_text or "approve" in combined_text
