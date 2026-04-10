"""
Data Analyst Agent

Specialises in querying data sources and computing statistics.
Uses LangGraph's prebuilt ReAct agent pattern with BigQuery tools.

After completing its task, it hands back to the supervisor (A2A).
"""
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.types import Command
from state import PipelineState
from tools import query_address_records, get_deduplication_stats
import json

SYSTEM_PROMPT = """You are a data analyst agent specializing in address data pipelines.

You have access to:
- query_address_records: fetch address records from BigQuery
- get_deduplication_stats: compute deduplication statistics for a table

Complete the assigned task using the available tools, then summarize your findings clearly.
Always return structured data when possible.
"""


def data_analyst_node(state: PipelineState) -> Command:
    """
    Data analyst node: runs a ReAct tool-calling loop to fulfil the task,
    then hands back to the supervisor with updated raw_data.
    """
    llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)
    tools = [query_address_records, get_deduplication_stats]

    agent = create_react_agent(llm, tools, prompt=SystemMessage(content=SYSTEM_PROMPT))

    result = agent.invoke({"messages": [{"role": "user", "content": state.task}]})

    # Extract any JSON data from the last tool result or message
    raw_data = []
    for msg in result["messages"]:
        if hasattr(msg, "content") and isinstance(msg.content, str):
            try:
                parsed = json.loads(msg.content)
                if isinstance(parsed, list):
                    raw_data = parsed
                    break
                elif isinstance(parsed, dict):
                    raw_data = [parsed]
            except (json.JSONDecodeError, TypeError):
                continue

    # The last AI message is the summary for the supervisor
    last_message = result["messages"][-1]

    return Command(
        goto="supervisor",
        update={
            "current_agent": "supervisor",
            "raw_data": raw_data,
            "messages": [last_message],
        },
    )
