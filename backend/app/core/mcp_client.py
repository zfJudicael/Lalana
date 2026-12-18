"""Helper to call the Lalana MCP server (app/core/mcp_client.py)."""
import os

from fastmcp import Client

MCP_URL = os.getenv("LALANA_MCP_URL", "http://127.0.0.1:8001/mcp")


async def call_mcp_tool(name: str, args: dict):
    """Call one MCP tool and return its data. Raises on failure (ToolError, connection...)."""
    async with Client(MCP_URL) as client:
        res = await client.call_tool(name, args)
    return res.data if res.data is not None else res.structured_content