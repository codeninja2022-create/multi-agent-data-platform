"""
MCP Server — Data Tools

Exposes BigQuery query tools and enrichment tools as an MCP server.
This lets any MCP-compatible client (Claude Code, Claude Desktop,
Cursor, etc.) use these tools without any custom integration code.

Usage:
    python -m mcp_servers.data_tools_server

    # Or add to Claude Code:
    # claude mcp add-json data-tools '{
    #   "type": "stdio",
    #   "command": "python",
    #   "args": ["-m", "mcp_servers.data_tools_server"]
    # }'

Protocol:  MCP (stdio transport)
"""
import json
import sys
import asyncio
from tools import (
    query_address_records,
    get_deduplication_stats,
    enrich_addresses,
    calculate_enrichment_cost,
)

# ---------------------------------------------------------------------------
# Tool registry
# ---------------------------------------------------------------------------
TOOLS = {
    "query_address_records": {
        "description": query_address_records.description,
        "fn": query_address_records,
        "input_schema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 10},
                "state_filter": {"type": "string", "default": ""},
            },
        },
    },
    "get_deduplication_stats": {
        "description": get_deduplication_stats.description,
        "fn": get_deduplication_stats,
        "input_schema": {
            "type": "object",
            "properties": {
                "table": {"type": "string", "default": "Address_History"},
            },
        },
    },
    "enrich_addresses": {
        "description": enrich_addresses.description,
        "fn": enrich_addresses,
        "input_schema": {
            "type": "object",
            "properties": {
                "records_json": {"type": "string"},
            },
            "required": ["records_json"],
        },
    },
    "calculate_enrichment_cost": {
        "description": calculate_enrichment_cost.description,
        "fn": calculate_enrichment_cost,
        "input_schema": {
            "type": "object",
            "properties": {
                "unique_addresses": {"type": "integer"},
                "cost_per_call": {"type": "number", "default": 0.002},
            },
            "required": ["unique_addresses"],
        },
    },
}


def handle_message(message: dict) -> dict:
    """Route an incoming MCP JSON-RPC message to the right handler."""
    method = message.get("method", "")
    msg_id = message.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "data-tools-mcp", "version": "1.0.0"},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": msg_id,
            "result": {
                "tools": [
                    {"name": k, "description": v["description"], "inputSchema": v["input_schema"]}
                    for k, v in TOOLS.items()
                ]
            },
        }

    if method == "tools/call":
        name = message["params"]["name"]
        args = message["params"].get("arguments", {})
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        try:
            result = TOOLS[name]["fn"].invoke(args)
            return {"jsonrpc": "2.0", "id": msg_id, "result": {"content": [{"type": "text", "text": result}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32000, "message": str(e)}}

    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


async def run_server():
    """Read JSON-RPC messages from stdin, write responses to stdout."""
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await asyncio.get_event_loop().connect_read_pipe(lambda: protocol, sys.stdin)

    writer_transport, writer_protocol = await asyncio.get_event_loop().connect_write_pipe(
        asyncio.BaseProtocol, sys.stdout
    )

    while True:
        try:
            line = await reader.readline()
            if not line:
                break
            message = json.loads(line.decode())
            response = handle_message(message)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
        except (json.JSONDecodeError, KeyError):
            continue
        except EOFError:
            break


if __name__ == "__main__":
    asyncio.run(run_server())
