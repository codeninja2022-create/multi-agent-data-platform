# Multi-Agent Data Intelligence Platform

## What this project does
A production-pattern multi-agent system built with LangGraph + Claude + MCP.
Demonstrates supervisor orchestration, A2A handoffs, and MCP tool integration
applied to a real-world address data pipeline use case.

## Stack
- **LangGraph** — agent orchestration, state management, graph routing
- **Claude (Anthropic)** — LLM backbone for all agents (claude-haiku-4-5-20251001)
- **MCP** — custom stdio MCP server exposing data tools
- **Python 3.11+**

## Key concepts implemented
| Concept | Where |
|---------|-------|
| Multi-agent | `agents/supervisor.py` orchestrates 3 sub-agents |
| A2A handoff | `Command(goto=...)` in every agent node |
| MCP server | `mcp_servers/data_tools_server.py` |
| Shared state | `state/schema.py` — PipelineState flows through all nodes |
| Tool use | `tools/` — BigQuery + Enrichment tools |
| Streaming | `main.py --stream` flag |
| Checkpointing | `graphs/pipeline_graph.py` — MemorySaver for replay |

## Coding conventions
- Every agent node returns `Command(goto=..., update={...})`
- Never mutate state directly — always return updates via Command
- Tools are LangChain `@tool` decorated functions; swap mock→real without changing agent code
- Use `claude-haiku-4-5-20251001` for sub-agents (fast + cheap), `claude-sonnet-4-6` for supervisor if needed

## LangGraph docs
- Reference: https://langchain-ai.github.io/langgraph/
- MCP adapters: https://github.com/langchain-ai/langchain-mcp-adapters

## Running
```bash
python main.py                    # full pipeline, batch mode
python main.py --stream           # stream agent outputs
python main.py --query "..."      # custom task
```
