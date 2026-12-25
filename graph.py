from typing import Annotated, TypedDict
import requests
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from config import GEMINI_MODEL, MAX_REQUERY
from retriever import retrieve


# --- 1. Tools ---
@tool
def search_company_docs(query: str) -> str:
    """Search internal company policy documents for answers."""
    docs = retrieve(query)
    if not docs:
        return "NO_RELEVANT_DOCS"
    results = []
    for d in docs:
        source = d.metadata.get("source", "unknown")
        page = d.metadata.get("page", "?")
        clean_text = " ".join(d.page_content.split())
        results.append(f"[{source} - page {page}]: {clean_text}")
    return "\n\n".join(results)


@tool
def get_public_holidays(country_code: str, year: int = 2026) -> str:
    """Fetch public holidays from an external API (e.g., country_code='EG' or 'US')."""
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code.upper()}"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return f"Could not fetch holidays for {country_code}."
        holidays = resp.json()[:6]
        return "\n".join(f"{h['date']}: {h['localName']} ({h['name']})" for h in holidays)
    except Exception as e:
        return f"API error: {e}"


tools = [search_company_docs, get_public_holidays]


# --- 2. Graph State ---
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    requery_count: int


# --- 3. Nodes ---
base_llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, max_retries=3)
llm_with_tools = base_llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are DocuMind, an AI assistant for company documents. "
    "Use `search_company_docs` ONCE for internal policies and `get_public_holidays` for official holiday dates. "
    "Once you receive the tool output, immediately write the final answer citing the document name and page number. "
    "Only re-query if the retrieved context completely lacks the answer."
)


def agent_node(state: AgentState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    # If max retries reached, force a final text answer without tools
    if state.get("requery_count", 0) >= MAX_REQUERY:
        response = base_llm.invoke(messages)
    else:
        response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(tools)


def route_after_agent(state: AgentState):
    last_msg = state["messages"][-1]
    if getattr(last_msg, "tool_calls", None):
        return "tools"
    return END


def count_queries_node(state: AgentState):
    return {"requery_count": state.get("requery_count", 0) + 1}


# --- 4. Build Graph ---
workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", tool_node)
workflow.add_node("count_queries", count_queries_node)

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", route_after_agent, {"tools": "tools", END: END})
workflow.add_edge("tools", "count_queries")
workflow.add_edge("count_queries", "agent")

app_graph = workflow.compile()


def ask_documind(question: str) -> str:
    result = app_graph.invoke({"messages": [HumanMessage(content=question)], "requery_count": 0})
    content = result["messages"][-1].content
    if isinstance(content, list):
        return "".join(block.get("text", "") for block in content if isinstance(block, dict))
    return str(content)


if __name__ == "__main__":
    print("Q1 (Internal Doc):")
    print(ask_documind("Who approves temporary remote work arrangements?"), "\n")
    print("Q2 (External API Tool):")
    print(ask_documind("What are the first few public holidays in Egypt in 2026?"))
