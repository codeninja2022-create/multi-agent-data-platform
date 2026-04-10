# 🤖 Multi-Agent Data Intelligence Platform

A production-pattern multi-agent system built with **LangGraph**, **Claude (Anthropic)**, and **MCP (Model Context Protocol)**. Demonstrates real-world AI engineering concepts applied to a data pipeline use case.

---

## 🏗️ Architecture

```
User Request
     │
     ▼
┌─────────────────────────────────────────────────────┐
│                   SUPERVISOR AGENT                  │
│   Orchestrates sub-agents using LangGraph Commands  │
└──────────┬───────────────┬───────────────┬──────────┘
           │               │               │
     A2A Handoff     A2A Handoff     A2A Handoff
           │               │               │
           ▼               ▼               ▼
   ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
   │ DATA ANALYST │ │  ENRICHMENT  │ │    REPORT    │
   │              │ │              │ │              │
   │ • BigQuery   │ │ • Address    │ │ • Synthesise │
   │   queries    │ │   enrichment │ │   findings   │
   │ • Dedup      │ │ • Geo lookup │ │ • Markdown   │
   │   stats      │ │ • Cost calc  │ │   output     │
   └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
          │                │                │
          └────────────────┴────────────────┘
                           │
                    MCP Tool Layer
                           │
          ┌────────────────┴────────────────┐
          │         MCP SERVER               │
          │  • query_address_records         │
          │  • get_deduplication_stats       │
          │  • enrich_addresses              │
          │  • calculate_enrichment_cost     │
          └──────────────────────────────────┘
```

---

## 🧠 Key Concepts Demonstrated

### Multi-Agent Orchestration
A **Supervisor** agent dynamically routes work to specialised sub-agents based on task context. No hardcoded routing — the supervisor uses an LLM call to decide the next step.

### A2A (Agent-to-Agent) Communication
Agents hand off control using LangGraph's `Command(goto=...)` primitive. Each agent:
1. Does its work
2. Updates shared `PipelineState`
3. Returns a `Command` pointing to the next agent

```python
# A2A handoff — data_analyst returns to supervisor after completing its task
return Command(
    goto="supervisor",
    update={"raw_data": enriched_records, "current_agent": "supervisor"},
)
```

### MCP (Model Context Protocol)
A custom **stdio MCP server** exposes data tools to any MCP-compatible client. Register it with Claude Code in one command:

```bash
claude mcp add-json data-tools '{
  "type": "stdio",
  "command": "python",
  "args": ["-m", "mcp_servers.data_tools_server"]
}'
```

### LangGraph State Machine
Shared `PipelineState` (Pydantic model) flows through every node. `add_messages` reducer appends messages across agent turns, preserving the full A2A trace.

---

## 📁 Project Structure

```
multi-agent-data-platform/
│
├── agents/                    # One file per agent
│   ├── supervisor.py          # Orchestrator — routes to sub-agents via A2A
│   ├── data_analyst.py        # Queries data, computes stats
│   ├── enrichment.py          # Enriches records via external API
│   └── report.py              # Synthesises final report
│
├── graphs/
│   └── pipeline_graph.py      # StateGraph assembly + compilation
│
├── mcp_servers/
│   └── data_tools_server.py   # Custom MCP server (stdio transport)
│
├── tools/
│   ├── bigquery_tool.py       # BigQuery query tools (mock → real swap)
│   └── enrichment_tool.py     # Address enrichment tools (mock → real swap)
│
├── state/
│   └── schema.py              # PipelineState — shared across all agents
│
├── main.py                    # Entry point (batch + streaming modes)
├── CLAUDE.md                  # Context file for Claude Code
├── requirements.txt
└── .env.example
```

---

## 🚀 Quick Start

### 1. Clone and set up

```bash
git clone https://github.com/YOUR_USERNAME/multi-agent-data-platform.git
cd multi-agent-data-platform

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run

```bash
# Full pipeline — batch mode
python main.py

# Stream agent outputs as they happen
python main.py --stream

# Custom query
python main.py --query "Analyse deduplication stats for the Address_History table"
```

### 4. Register the MCP server with Claude Code

```bash
# From the project root, after installing Claude Code:
claude mcp add-json data-tools '{
  "type": "stdio",
  "command": "python",
  "args": ["-m", "mcp_servers.data_tools_server"]
}'

# Verify it loaded
claude mcp list
```

---

## 💡 Production Notes

The mock implementations in `tools/` are designed to be swapped for real integrations without touching any agent code:

| Mock | Production swap |
|------|----------------|
| `_MOCK_ADDRESS_RECORDS` | `google.cloud.bigquery.Client()` query |
| `_mock_enrich()` | Authenticated HTTP call to enrichment API |
| `MemorySaver` | `AsyncPostgresSaver` for persistent checkpointing |

### Scaling pattern (inspired by real pipeline work)
This project models an address deduplication + enrichment pipeline that processes ~3M records/day. The dedup stats tool (`get_deduplication_stats`) demonstrates how DAG-side deduplication reduces ~3M API calls to ~50K unique addresses — a **98%+ reduction** in enrichment API costs.

---

## 🔧 Extending the Project

### Add a new agent

```python
# 1. Create agents/my_agent.py
def my_agent_node(state: PipelineState) -> Command:
    # ... do work ...
    return Command(goto="supervisor", update={"my_field": result})

# 2. Register in graphs/pipeline_graph.py
builder.add_node("my_agent", my_agent_node)

# 3. Supervisor will automatically route to it
```

### Add a new MCP tool

```python
# 1. Define in tools/my_tool.py
@tool
def my_tool(input: str) -> str:
    """Tool description shown to the LLM."""
    ...

# 2. Register in mcp_servers/data_tools_server.py TOOLS dict
# 3. Import in any agent that needs it
```

---

## 📚 Learning Resources

| Concept | Resource |
|---------|----------|
| LangGraph multi-agent | https://langchain-ai.github.io/langgraph/concepts/multi_agent/ |
| A2A handoffs | https://langchain-ai.github.io/langgraph/how-tos/command/ |
| MCP protocol | https://modelcontextprotocol.io |
| Claude Code + MCP | https://code.claude.com/docs/en/mcp |
| LangGraph + MCP adapters | https://github.com/langchain-ai/langchain-mcp-adapters |

---

## 🛠️ Tech Stack

- **[LangGraph](https://github.com/langchain-ai/langgraph)** — Agent orchestration framework
- **[Claude (Anthropic)](https://www.anthropic.com)** — LLM backbone (`claude-haiku-4-5-20251001`)
- **[MCP](https://modelcontextprotocol.io)** — Tool integration protocol
- **[LangChain](https://python.langchain.com)** — Tool definitions, message types
- **[Pydantic v2](https://docs.pydantic.dev)** — State schema validation
- **Python 3.11+**

---

## 📄 License

MIT
