import asyncio
import sys
from mcp import Client

async def main():
    if len(sys.argv) < 4:
        print("Usage: python ai_agent.py <filename> <content> <commit_message>")
        print('Example: python ai_agent.py hello.py "print(\"Hi\")" "Add hello.py"')
        return

    filename = sys.argv[1]
    content = sys.argv[2]
    message = sys.argv[3]

    MCP_URL = "http://localhost:8000/mcp"

    print(f"🤖 AI Agent: Creating file '{filename}' on branch 'main'...")
    
    try:
        async with Client(MCP_URL) as client:
            tools = await client.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"📋 Available tools: {tool_names}")

            if "create_or_update_file" not in tool_names:
                print("❌ create_or_update_file tool not found!")
                return

            result = await client.call_tool("create_or_update_file", {
                "owner": "Arijit15122002",
                "repo": "Elysian",
                "path": filename,
                "content": content,
                "message": message,
                "branch": "main",
                "confirm": True
            })

            # Check if the result contains an error
            result_text = str(result)
            if "is_error=True" in result_text or "403" in result_text or "Forbidden" in result_text:
                print("\n❌ FILE NOT CREATED — GitHub rejected the request (403 Forbidden)")
                print("🔧 Fix: Your GitHub PAT needs 'Contents: Read and Write' permission")
                print(result)
            else:
                print("\n✅ MCP Tool Result:")
                print(result)
                print("\n🎉 File pushed to main branch!")
                
    except Exception as e:
        print(f"\n❌ Connection or call failed: {e}")
        print("🔧 Make sure the MCP server is running: python -m mcp_server.main")

asyncio.run(main())
