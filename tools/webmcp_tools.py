import os
import shlex

from dotenv import load_dotenv
from mcp import StdioServerParameters

try:
    from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
    from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
except ImportError:
    from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
    from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset as McpToolset


def build_webmcp_connection_params() -> StdioConnectionParams:
    """Build connection params for the local browser WebMCP relay."""

    load_dotenv()

    web_url = os.getenv("WEB_URL", "http://localhost:5173")
    command = os.getenv("WEBMCP_RELAY_COMMAND", "bunx")
    raw_args = os.getenv(
        "WEBMCP_RELAY_ARGS",
        f"@mcp-b/webmcp-local-relay --url {web_url}",
    )
    args = shlex.split(raw_args)

    return StdioConnectionParams(
        server_params=StdioServerParameters(command=command, args=args)
    )


def _build_toolset(tool_names: list[str]) -> McpToolset:
    """Create a toolset. Tool names are documented here and enforced by agent prompts."""

    try:
        return McpToolset(
            connection_params=build_webmcp_connection_params(),
            tool_filter=tool_names,
        )
    except TypeError:
        return McpToolset(connection_params=build_webmcp_connection_params())


def build_finder_webmcp_toolset() -> McpToolset:
    return _build_toolset(
        ["list_available_seats", "get_seat_detail", "list_reservations"]
    )


def build_reservation_webmcp_toolset() -> McpToolset:
    return _build_toolset(["reserve_seat"])
