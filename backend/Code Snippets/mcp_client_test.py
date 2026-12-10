import asyncio
from pathlib import Path
from fastmcp import Client

# SERVER_FILE = "backend/mcp_servers/weather_server.py"
# SAMPLE_INPUTS = {"get_city_weather": {"city": "Delhi"}}
SERVER_FILE = "backend/mcp_servers/KnowledgeBase/knowledgeBaseServer.py"
SAMPLE_INPUTS = {"search_knowledge_base": {"query": "How much is the daily allowance for domestic trips?"}}

def result_to_text(result):
    parts = []
    for item in result.content:
        if hasattr(item, "text"):
            parts.append(item.text)
    
    return "\n".join(parts).strip() if parts else str(result)


# Define an async coroutine because MCP client operations (list_tools, call_tool)
# perform asynchronous I/O and require `await`.
async def main():
    # `Client(Path(SERVER_FILE))` detects the .py file and starts it as a subprocess via stdio transport.
    # `async with` opens the MCP connection/handshake on entry and cleanly shuts down the subprocess on exit.
    async with Client(Path(SERVER_FILE)) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tools")
        print(f"\nTools:")
        for tool in tools:
            print(f"Tool          : {tool.name}\n")
            print(f"Description   : {tool.description}\n")
            print(f"Input Schema  : {tool.input_schema}\n")
            print(f"Output Schema : {tool.output_schema}\n")

            result = await client.call_tool(tool.name, SAMPLE_INPUTS.get(tool.name, {}))
            print(f"Result        : {result_to_text(result)}\n")

# Calling `main()` alone only returns a coroutine object (Pending task), without running it.
# `asyncio.run()` creates an event loop, executes `main()` until it finishes, and closes the loop.
asyncio.run(main())
