"""
Supervisor Agent

The supervisor is the entry point of the multi-agent graph.
It receives the user's request, decides which sub-agent to invoke,
and hands off control using LangGraph's Command pattern (A2A).

A2A (Agent-to-Agent) flow:
    User → Supervisor → DataAnalyst → Supervisor → Enrichment → Supervisor → Report → END
"""
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import Command
from state import PipelineState

SYSTEM_PROMPT = """You are a supervisor orchestrating a multi-agent data pipeline.

You have three specialized sub-agents available:
1. data_analyst   — queries data sources, computes stats, deduplication analysis
2. enrichment     — enriches records with external API data (geolocation, standardization)
3. report         — synthesizes findings into a clear business report

Your job:
- Understand the user's request
- Route to the right sub-agent by specifying the next agent and a clear task
- After each sub-agent completes, decide what to do next
- When all work is done, route to "end"

Respond ONLY with a JSON object:
{
  "next_agent": "<data_analyst|enrichment|report|end>",
  "task": "<clear task description for the next agent>"
}
"""


def supervisor_node(state: PipelineState) -> Command:
    """
    Supervisor node: reads state, decides next agent via LLM, issues Command.

    LangGraph Command is the A2A primitive — it tells the graph engine
    to jump to a specific node with an optional state update.
    """
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)

    # Build context summary for the supervisor
    context_parts = [f"User request: {state.messages[-1].content if state.messages else 'No request yet'}"]
    if state.raw_data:
        context_parts.append(f"Data already fetched: {len(state.raw_data)} records")
    if state.enriched_data:
        context_parts.append(f"Enriched records: {len(state.enriched_data)}")
    if state.final_report:
        context_parts.append("Report: already generated")

    context = "\n".join(context_parts)

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=context),
    ])

    import json
    try:
        decision = json.loads(response.content)
    except json.JSONDecodeError:
        # Fallback: if LLM doesn't return clean JSON, end gracefully
        decision = {"next_agent": "end", "task": ""}

    next_agent = decision.get("next_agent", "end")
    task = decision.get("task", "")

    return Command(
        goto=next_agent,
        update={
            "current_agent": next_agent,
            "task": task,
        },
    )
