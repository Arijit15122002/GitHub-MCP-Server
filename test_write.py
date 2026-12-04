import asyncio
from mcp import Client

async def main():
    async with Client("http://localhost:8000/mcp") as client:
        print("--- WRITE: create_issue ---")
        result = await client.call_tool("create_issue", {
            "owner": "Arijit15122002",
            "repo": "Elysian",
            "title": "AI Agent Write Test",
            "body": "This issue was created by the AI agent via MCP server for interview demo.",
            "confirm": True
        })
        print(result)
        print("\n--- Write test complete ---")

asyncio.run(main())
