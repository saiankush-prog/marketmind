# backend/graph/workflow.py

from langgraph.graph import StateGraph, START, END

from backend.graph.state import MarketMindState
from backend.agents.news_agent import news_agent_node
from backend.agents.fundamentals_agent import fundamentals_agent_node
from backend.agents.technical_agent import technical_agent_node
from backend.agents.writer_agent import writer_agent_node

def build_graph():
    graph = StateGraph(MarketMindState)

    # Register each agent as a node
    graph.add_node("news", news_agent_node)
    graph.add_node("fundamentals", fundamentals_agent_node)
    graph.add_node("technical", technical_agent_node)
    graph.add_node("writer", writer_agent_node)

    # Fan-out: all three run off START, with no dependency on each other
    graph.add_edge(START, "news")
    graph.add_edge(START, "fundamentals")
    graph.add_edge(START, "technical")

    # Fan-in: writer only runs once ALL three predecessors complete
    graph.add_edge("news", "writer")
    graph.add_edge("fundamentals", "writer")
    graph.add_edge("technical", "writer")

    graph.add_edge("writer", END)

    return graph.compile()

# Built once at import time — reused across every request, not rebuilt per-run
market_mind_graph = build_graph()