"""
Enrichment Agent

Specialises in enriching address records via external APIs.
Analogous to calling Syntelliread / Address Analyzer in a real pipeline.

Demonstrates:
- Tool use within an agent node
- Processing data from a previous agent (raw_data from data_analyst)
- A2A handoff back to supervisor
"""
import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.types import Command
from state import PipelineState
from tools import enrich_addresses, calculate_enrichment_cost

SYSTEM_PROMPT = """You are an address enrichment agent.

You specialise in:
- enrich_addresses: add geolocation, standardization, and deliverability scores to address records
- calculate_enrichment_cost: estimate API costs for a given volume of addresses

When you receive address records, enrich them and report the results including
any undeliverable addresses and cost estimates.
"""


def enrichment_node(state: PipelineState) -> Command:
    """
    Enrichment node: takes raw_data from state (populated by data_analyst),
    enriches it, and hands back to supervisor with enriched_data.
    """
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)
    tools = [enrich_addresses, calculate_enrichment_cost]

    agent = create_react_agent(llm, tools, prompt=SystemMessage(content=SYSTEM_PROMPT))

    # Pass raw data as part of the task context
    task_with_data = state.task
    if state.raw_data:
        task_with_data += f"\n\nAddress records to enrich:\n{json.dumps(state.raw_data)}"

    result = agent.invoke({"messages": [{"role": "user", "content": task_with_data}]})

    # Extract enriched records from tool outputs
    enriched_data = []
    for msg in result["messages"]:
        if hasattr(msg, "content") and isinstance(msg.content, str):
            try:
                parsed = json.loads(msg.content)
                if isinstance(parsed, list) and parsed and "enrichment_source" in parsed[0]:
                    enriched_data = parsed
                    break
            except (json.JSONDecodeError, TypeError):
                continue

    last_message = result["messages"][-1]

    return Command(
        goto="supervisor",
        update={
            "current_agent": "supervisor",
            "enriched_data": enriched_data,
            "messages": [last_message],
        },
    )
