import asyncio
from mcp import Client

async def main():
    async with Client("http://localhost:8000/mcp") as client:
        # List tools
        tools = await client.list_tools()
        print("Available tools:", [t.name for t in tools.tools])
        
        # Read issues
        result = await client.call_tool("get_issues", {
            "owner": "Arijit15122002",  # ✅ CORRECT (proven by test_client.py working)
            "repo": "Elysian",
            "state": "open",
            "limit": 5
        })
        print("\n--- READ: get_issues ---")
        print(result)

asyncio.run(main())
