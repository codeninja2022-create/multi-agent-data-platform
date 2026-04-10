"""
Report Agent

Synthesises all gathered data into a structured business report.
No tools needed — this is a pure LLM reasoning node.

Demonstrates: terminal agent node that routes to "end" after completion.
"""
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import Command
from state import PipelineState
import json

SYSTEM_PROMPT = """You are a technical report agent for a data engineering team.

Write clear, structured reports that a hiring manager or tech lead can understand.
Include:
- Executive Summary (2-3 sentences)
- Key Findings (bullet points)
- Data Quality section (deliverability, duplicates)
- Cost Analysis (if available)
- Recommendations

Use markdown formatting. Be concise and data-driven.
"""


def report_node(state: PipelineState) -> Command:
    """
    Report node: reads all accumulated state, generates a final markdown report,
    then routes to "end" — terminating the graph.
    """
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)

    # Compile everything the report agent needs
    context = {
        "task": state.task,
        "records_fetched": len(state.raw_data),
        "records_enriched": len(state.enriched_data),
        "sample_enriched": state.enriched_data[:3] if state.enriched_data else [],
        "pipeline_summary": [
            m.content for m in state.messages
            if hasattr(m, "content") and isinstance(m.content, str)
        ][-5:],  # last 5 messages for context
    }

    prompt = f"""Generate a report based on this pipeline run:

{json.dumps(context, indent=2)}

The pipeline processed address data through: Data Analyst → Enrichment → Report agents.
"""

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ])

    return Command(
        goto="end",
        update={
            "current_agent": "end",
            "final_report": response.content,
            "messages": [response],
        },
    )
