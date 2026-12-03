from retriever import retrieve
from graph import ask_documind

TEST_SET = [
    {
        "question": "Who approves temporary remote work arrangements?",
        "expected_keyword": "coo",
    },
    {
        "question": "What happens if an employee cannot work remotely during an emergency?",
        "expected_keyword": "pto",
    },
    {
        "question": "Is remote work an ongoing entitlement for employees?",
        "expected_keyword": "no expectation",
    },
]


def run_evaluation():
    retrieval_hits = 0
    answer_hits = 0

    for item in TEST_SET:
        q = item["question"]
        kw = item["expected_keyword"].lower()

        # 1. Measure Retrieval Hit Rate
        docs = retrieve(q)
        context = " ".join(d.page_content.lower() for d in docs)
        if kw in context:
            retrieval_hits += 1

        # 2. Measure Answer Quality
        ans = ask_documind(q).lower()
        if kw in ans:
            answer_hits += 1

        print(f"Q: {q}")
        print(f"Ans: {' '.join(ans.split())[:160]}...\n")

    total = len(TEST_SET)
    print(f"Retrieval Hit Rate: {retrieval_hits}/{total} ({retrieval_hits/total:.0%})")
    print(f"Answer Accuracy:    {answer_hits}/{total} ({answer_hits/total:.0%})")


if __name__ == "__main__":
    run_evaluation()
