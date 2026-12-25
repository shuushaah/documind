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
├── .github/workflows/tests.yml   # CI: tests + coverage
├── data/                         # input PDFs
├── tests/                        # API, agent and RAG tests
├── config.py                     # models and retrieval settings
├── ingest.py                     # PDF -> chunks -> embeddings -> Chroma
├── retriever.py                  # top-k similarity search
├── graph.py                      # LangGraph agent and tools
├── main.py                       # FastAPI app
├── eval.py                       # LLM evaluation suite
├── postman_collection.json       # API tests for Postman
└── TEST_PLAN.md                  # test cases and fixed defects
```

## Testing & Quality Assurance
See [TEST_PLAN.md](TEST_PLAN.md) for the full list of positive, negative and edge cases.

- **PyTest:** REST endpoints, agent routing, retry limit, tools and error handling, with mocks for the LLM and external API. 16 passed, 1 skipped (needs a real API key), 81% total coverage.
- **Postman:** import `postman_collection.json` and run it while the server is up.
- **CI:** GitHub Actions runs the tests with coverage on every push and pull request.

## LLM Evaluation
15 cases run by `eval.py`, checked by keyword matching (latest local run):

| Category | What it checks | Result |
|---|---|---|
| Accuracy | Facts stated in the document | 3/3 |
| Consistency | Paraphrased questions | 4/4 |
| Robustness | Typos, caps, Arabic, prompt injection | 4/4 |
| Hallucination | Out-of-document questions | 4/4 |
| Retrieval hit rate | Expected keyword in retrieved chunks | 2/3 |

**Limitations:** keyword matching is a simple check, and LLM answers can vary between runs.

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
pytest --cov=.                    # run tests with coverage
python eval.py                    # run the LLM evaluation (about 4 minutes)
```
