"""
Multi-Agent Data Intelligence Platform
Entry point — run this to see all agents collaborate.

Usage:
    python main.py
    python main.py --query "analyse deduplication stats for Address_History table"
    python main.py --stream   # stream agent outputs token by token
"""
import argparse
import asyncio
import uuid
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from graphs import build_graph
from state import PipelineState

load_dotenv()

DEFAULT_QUERY = (
    "Fetch address records from the pipeline, check deduplication stats, "
    "enrich the records, and produce a data quality report."
)


def run_pipeline(query: str, stream: bool = False):
    """Run the multi-agent pipeline for a given user query."""
    graph = build_graph(checkpointing=True)
    thread_id = str(uuid.uuid4())

    initial_state = PipelineState(
        messages=[HumanMessage(content=query)],
    )

    config = {"configurable": {"thread_id": thread_id}}

    print("\n" + "═" * 60)
    print("  Multi-Agent Data Intelligence Platform")
    print("═" * 60)
    print(f"Query: {query}\n")

    if stream:
        # Stream mode: see each agent's output as it happens
        for chunk in graph.stream(initial_state, config=config, stream_mode="updates"):
            for node_name, update in chunk.items():
                print(f"\n[{node_name.upper()}]")
                if "messages" in update and update["messages"]:
                    msg = update["messages"][-1]
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    print(content[:500] + ("..." if len(content) > 500 else ""))
    else:
        # Batch mode: run to completion, print final report
        final_state = graph.invoke(initial_state, config=config)

        print("\n📊 AGENT EXECUTION TRACE:")
        for i, msg in enumerate(final_state["messages"], 1):
            role = getattr(msg, "type", "unknown")
            content = msg.content if hasattr(msg, "content") else str(msg)
            print(f"  [{i}] {role}: {content[:150]}...")

        print("\n" + "═" * 60)
        print("  FINAL REPORT")
        print("═" * 60)
        print(final_state.get("final_report", "No report generated."))

    print("\n" + "═" * 60)
    print(f"Thread ID (for resuming): {thread_id}")
    print("═" * 60 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-Agent Data Intelligence Platform")
    parser.add_argument("--query", type=str, default=DEFAULT_QUERY, help="Task for the agent pipeline")
    parser.add_argument("--stream", action="store_true", help="Stream agent outputs")
    args = parser.parse_args()

    run_pipeline(args.query, stream=args.stream)
