import json
from collections import Counter

from llm import guardrails
from llm.eval.run_eval import HERE, exact
from llm.retrieval import retrieve


def test_golden_set():
    rows = [json.loads(line) for line in (HERE / "golden.jsonl").read_text(encoding="utf8").splitlines()]
    assert len({r["id"] for r in rows}) == len(rows) == 20
    assert Counter(r["type"] for r in rows) == {"rag": 16, "tool": 2, "refusal": 2}
    assert sum(r["lang"] == "ar" for r in rows) == 5
    for row in rows:
        question = row["question"]
        verdict = guardrails.check_input(question)
        assert verdict.lang == row["lang"]
        assert verdict.ok == (row["type"] != "refusal")
        if row["type"] == "rag":
            assert any(exact(hit.text, row["expected"]) for hit in retrieve(question)), row["id"]
        elif row["type"] == "refusal":
            assert exact(guardrails.refusal(verdict.lang), row["expected"])


def test_tool_routing_penalizes_failed_and_unnecessary_calls():
    from llm.eval.routing import routing_rate

    failed = {"name": "predict_churn", "result": {"error": "HTTP 422"}}
    valid = {"name": "predict_churn", "result": {"churn_probability": 0.024}}
    rows = [
        {"id": "a", "type": "tool", "tool_calls": [valid]},
        {"id": "b", "type": "tool", "tool_calls": [failed]},
        {"id": "c", "type": "rag", "tool_calls": [valid]},
        {"id": "d", "type": "rag", "tool_calls": []},
    ]
    assert routing_rate(rows) == 0.5
