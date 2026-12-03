# DocuMind — Agentic RAG Assistant for Company Documents

An agentic Retrieval-Augmented Generation (RAG) system that answers questions
grounded in your PDF documents. A LangGraph agent decides when to retrieve,
generates the answer with an LLM, and re-queries when the retrieved context
is not enough.

## Tech Stack
Python · LangChain · LangGraph · Chroma (vector DB) · Google Gemini · FastAPI · PyTest

## How It Works
1. **Ingest**: load PDFs, split into chunks, embed, store in Chroma.
2. **Retrieve**: find the top-k chunks most similar to the question.
3. **Agent (LangGraph)**: nodes decide whether to retrieve, generate an answer,
   or re-query if the context is insufficient (max 2 attempts).
4. **Tools**: a document retriever and an API-based tool, via tool calling.

## Project Structure
```
documind/
├── data/          # input PDFs
├── config.py      # models and retrieval settings
├── ingest.py      # PDF -> chunks -> embeddings -> Chroma
├── graph.py       # LangGraph agent
├── main.py        # FastAPI app
└── tests/         # PyTest unit tests
```

## Retrieval Settings
| Setting | Value |
|---|---|
| Chunk size | 800 |
| Chunk overlap | 100 |
| Top-k | 4 |
| Max re-query attempts | 2 |

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```
Create a `.env` file:
```
GOOGLE_API_KEY=your_key_here
GEMINI_MODEL=your_chat_model
EMBEDDING_MODEL=your_embedding_model
```

## Usage
```bash
python ingest.py                  # build the vector database from data/
uvicorn main:app --reload         # start FastAPI server (docs at /docs)
pytest                            # run unit tests
python eval.py                    # run retrieval & answer accuracy evaluation
```
