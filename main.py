import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from graph import ask_documind
from ingest import load_pdfs, split_docs, build_vector_db
from config import DATA_DIR

logger = logging.getLogger(__name__)

app = FastAPI(
    title="DocuMind API",
    description="Agentic RAG Assistant for Company Documents",
    version="1.0.0",
)


class QuestionRequest(BaseModel):
    question: str


class AnswerResponse(BaseModel):
    question: str
    answer: str


@app.get("/")
def health_check():
    return {"status": "ok", "service": "DocuMind Agentic RAG"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(payload: QuestionRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        answer = ask_documind(payload.question)
        return AnswerResponse(question=payload.question, answer=answer)
    except Exception:
        logger.exception("Failed to answer question")
        raise HTTPException(status_code=500, detail="Internal server error.")


@app.post("/ingest")
def trigger_ingest():
    docs = load_pdfs(DATA_DIR)
    if not docs:
        raise HTTPException(status_code=404, detail="No PDF files found in data/.")
    chunks = split_docs(docs)
    build_vector_db(chunks)
    return {"status": "success", "pages_loaded": len(docs), "chunks_created": len(chunks)}
