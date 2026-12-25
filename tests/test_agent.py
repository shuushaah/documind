from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import graph


class FakeLLM:
    def __init__(self, reply):
        self.reply, self.calls = reply, 0

    def invoke(self, messages):
        self.calls += 1
        return self.reply()


def tool_call(name, args):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": "1"}])


def test_routes_to_tools_on_tool_call():
    msg = tool_call("search_company_docs", {"query": "x"})
    assert graph.route_after_agent({"messages": [msg]}) == "tools"


def test_ends_on_final_answer():
    assert graph.route_after_agent({"messages": [AIMessage(content="done")]}) == graph.END


def test_agent_stops_after_max_requeries(monkeypatch):
    looping = FakeLLM(lambda: tool_call("search_company_docs", {"query": "x"}))
    final = FakeLLM(lambda: AIMessage(content="final answer"))
    monkeypatch.setattr(graph, "llm_with_tools", looping)
    monkeypatch.setattr(graph, "base_llm", final)
    monkeypatch.setattr(graph, "retrieve", lambda q: [])
    assert graph.ask_documind("loop?") == "final answer"
    assert looping.calls == graph.MAX_REQUERY
    assert final.calls == 1


def test_doc_tool_cites_source_and_page(monkeypatch):
    doc = Document(page_content="Remote  policy", metadata={"source": "p.pdf", "page": 3})
    monkeypatch.setattr(graph, "retrieve", lambda q: [doc])
    out = graph.search_company_docs.invoke({"query": "remote"})
    assert out == "[p.pdf - page 3]: Remote policy"


def test_doc_tool_no_results(monkeypatch):
    monkeypatch.setattr(graph, "retrieve", lambda q: [])
    assert graph.search_company_docs.invoke({"query": "x"}) == "NO_RELEVANT_DOCS"


class FakeResponse:
    def __init__(self, status, data=None):
        self.status_code, self.data = status, data

    def json(self):
        return self.data


def test_holiday_tool_calls_correct_url(monkeypatch):
    seen = {}

    def fake_get(url, timeout):
        seen["url"] = url
        return FakeResponse(200, [{"date": "2026-01-01", "localName": "NY", "name": "New Year"}])

    monkeypatch.setattr(graph.requests, "get", fake_get)
    out = graph.get_public_holidays.invoke({"country_code": "us"})
    assert seen["url"] == "https://date.nager.at/api/v3/PublicHolidays/2026/US"
    assert "New Year" in out


def test_holiday_tool_handles_bad_status(monkeypatch):
    monkeypatch.setattr(graph.requests, "get", lambda url, timeout: FakeResponse(404))
    assert "Could not fetch" in graph.get_public_holidays.invoke({"country_code": "zz"})
