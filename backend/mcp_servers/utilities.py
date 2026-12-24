from datetime import datetime
from fastmcp import FastMCP

# Creates the MCP server instance (like `app = FastAPI()` in web apps).
# "utility-mcp" is the server name sent to MCP clients during handshake,
# and `mcp` holds the registered @mcp.tool() functions and handles `mcp.run()`.
mcp = FastMCP("utility-mcp")

# `@mcp.tool()` registers this Python function as an MCP tool AND auto-generates
# both the JSON schema (replacing manual TOOLS) and the dispatch mapping.
# FastMCP builds the schema automatically from Python introspection:
#   - name        -> function name ("get_current_time")
#   - description -> the docstring (""" ... """) right below `def`
#   - parameters  -> function arguments & type hints (empty `()` -> no parameters)
@mcp.tool()
def get_current_time():
    """ Returns the current date and time as a formattted string"""
    return datetime.now().strftime("%Y %m %d %H %M %S")


mcp.run(show_banner=False)