"""
State schema for the multi-agent pipeline.
Shared state flows through every agent in the LangGraph graph.
"""
from typing import Annotated, Any, Literal
from pydantic import BaseModel, Field
from langgraph.graph.message import add_messages


class PipelineState(BaseModel):
    """
    Central state object passed between all agents.

    LangGraph uses this as the graph's TypedDict — every node reads
    from and writes to this shared state. The `add_messages` reducer
    appends messages rather than overwriting, preserving the full
    conversation history across agent handoffs (A2A).
    """

    # Message history — accumulates across all agent turns (A2A trace)
    messages: Annotated[list, add_messages] = Field(default_factory=list)

    # Which agent is currently active
    current_agent: Literal["supervisor", "data_analyst", "enrichment", "report", "end"] = "supervisor"

    # Task handed to a sub-agent by the supervisor
    task: str = ""

    # Raw data returned by the data analyst agent
    raw_data: list[dict[str, Any]] = Field(default_factory=list)

    # Enriched records returned by the enrichment agent
    enriched_data: list[dict[str, Any]] = Field(default_factory=list)

    # Final report produced by the report agent
    final_report: str = ""

    # Structured metadata (token usage, latency, agent calls)
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Config:
        arbitrary_types_allowed = True
