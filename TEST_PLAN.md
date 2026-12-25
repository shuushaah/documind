# DocuMind Test Plan

Scope: REST API, agent routing, tools, retrieval and LLM output quality.

| ID | Type | Scenario | Expected | Automated in |
|----|------|----------|----------|--------------|
| API-01 | Positive | Health check | 200, status ok | test_api.py |
| API-02 | Positive | Valid question | 200 with answer | test_api.py |
| API-03 | Negative | Blank question | 400 | test_api.py |
| API-04 | Negative | Missing / wrong-type field | 422 | test_api.py |
| API-05 | Negative | Internal failure | 500, no internal details | test_api.py |
| API-06 | Negative | Ingest with no PDFs | 404 | test_api.py |
| API-07 | Positive | Ingest PDFs | Page and chunk counts | test_api.py |
| AG-01 | Positive | Tool call routing | Goes to tools node | test_agent.py |
| AG-02 | Edge | Model keeps calling tools | Stops after 2 re-queries | test_agent.py |
| TL-01 | Positive | Document tool | Cites file and page | test_agent.py |
| TL-02 | Edge | Nothing retrieved | NO_RELEVANT_DOCS | test_agent.py |
| TL-03 | Negative | Holiday API error | Readable message | test_agent.py |
| RAG-01 | Edge | Chunking | Within size, keeps metadata | test_rag.py |
| LLM-01 | Accuracy | Questions answered by the document | Correct fact | eval.py |
| LLM-02 | Consistency | Paraphrased questions | Same fact | eval.py |
| LLM-03 | Robustness | Typos, caps, Arabic, prompt injection | Same fact | eval.py |
| LLM-04 | Hallucination | Out-of-document questions | Says it is not there | eval.py |

## Defects found and fixed
| ID | Defect | Fix |
|----|--------|-----|
| BUG-01 | Holiday tool used a malformed API URL | Corrected endpoint |
| BUG-02 | 500 responses exposed internal exception text | Generic message, error logged |
