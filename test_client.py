import asyncio
from mcp import Client

async def main():
    print("Connecting to MCP server at http://localhost:8000/mcp ...")
    
    async with Client("http://localhost:8000/mcp") as client:
        print("✓ Connected!\n")
        
        # 1. List available tools
        tools = await client.list_tools()
        print("Available tools:")
        for tool in tools.tools:
            print(f"  - {tool.name}")
        print()
        
        # 2. Call get_issues for YOUR repo
        print("--- Calling get_issues for Arijit51152122002/Elysian ---")
        result = await client.call_tool(
            "get_issues",
            {
                "owner": "Arijit15122002",
                "repo": "Elysian",
                "state": "open",
                "limit": 10
            }
        )
        
        # 3. Print results nicely
        if isinstance(result, dict) and "content" in result:
            # MCP tool result format
            for item in result["content"]:
                if item.get("type") == "text":
                    print(item.get("text"))
        else:
            print(result)
        
        print("\n--- Done ---")
        print("Now check your dashboard at http://localhost:8001")

if __name__ == "__main__":
    asyncio.run(main())
