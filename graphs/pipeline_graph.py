"""
Pipeline Graph

Assembles the multi-agent graph using LangGraph's StateGraph.

Architecture:
                        ┌─────────────────┐
                        │                 │
              ┌────────►│  data_analyst   │──────┐
              │         │                 │      │
              │         └─────────────────┘      │
              │                                  ▼
    ┌─────────────────┐              ┌─────────────────┐
    │                 │              │                 │
    │   supervisor    │◄─────────────│   supervisor    │
    │                 │              │                 │
    └─────────────────┘              └─────────────────┘
              │                                  ▲
              │         ┌─────────────────┐      │
              └────────►│   enrichment    │──────┘
              │         │                 │
              │         └─────────────────┘
              │
              │         ┌─────────────────┐
              └────────►│     report      │──► END
                        │                 │
                        └─────────────────┘

The supervisor uses LangGraph's Command(goto=...) for dynamic routing —
this is the A2A (Agent-to-Agent) pattern.
"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from state import PipelineState
from agents import supervisor_node, data_analyst_node, enrichment_node, report_node


def build_graph(checkpointing: bool = True):
    """
    Build and compile the multi-agent LangGraph pipeline.

    Args:
        checkpointing: If True, attach an in-memory checkpointer so the
                       graph can be interrupted/resumed (useful for debugging
                       or human-in-the-loop patterns).

    Returns:
        Compiled LangGraph CompiledStateGraph ready for .invoke() or .stream()
    """
    builder = StateGraph(PipelineState)

    # ── Register nodes ────────────────────────────────────────────────────
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("data_analyst", data_analyst_node)
    builder.add_node("enrichment", enrichment_node)
    builder.add_node("report", report_node)

    # ── Entry point ───────────────────────────────────────────────────────
    # All runs start at the supervisor
    builder.add_edge(START, "supervisor")

    # ── Dynamic routing via Command(goto=...) ─────────────────────────────
    # Nodes themselves return Command objects that specify the next node.
    # This is the A2A pattern — no static edges between sub-agents.
    # The supervisor can route to any agent, and agents always return to supervisor.

    # supervisor routes dynamically → no add_edge needed for sub-agent routing
    # Sub-agents (data_analyst, enrichment) always return to supervisor via Command

    # Terminal: report routes to END
    builder.add_edge("report", END)

    # ── Compile ───────────────────────────────────────────────────────────
    checkpointer = MemorySaver() if checkpointing else None
    return builder.compile(checkpointer=checkpointer)


# Singleton graph instance for import convenience
pipeline_graph = build_graph()
