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

    # CHANGE THIS to your Render URL after deployment
    # MCP_URL = "https://github-mcp-server-xvci.onrender.com/mcp"
    MCP_URL = "http://0.0.0.0:8000/mcp"

    print(f"🤖 AI Agent: Creating file '{filename}' on branch 'main'...")
    print(f"🌐 Connecting to: {MCP_URL}")
    
    try:
        async with Client(MCP_URL) as client:
            tools = await client.list_tools()
            tool_names = [t.name for t in tools.tools]
            print(f"📋 Available tools: {tool_names}")

            if "create_or_update_file" not in tool_names:
                print("❌ create_or_update_file tool not found on server!")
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

            result_text = str(result)
            if "is_error=True" in result_text or "403" in result_text or "Forbidden" in result_text:
                print("\n❌ FILE NOT CREATED — GitHub rejected the request (403 Forbidden)")
                print("🔧 Fix: Your GitHub PAT needs 'Contents: Read and Write' permission")
                print(result)
            else:
                print("\n✅ File successfully created on GitHub!")
                print(result)
                
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        print("🔧 Possible causes:")
        print("   1. Render free tier spun down — visit the URL in browser first to wake it")
        print("   2. Render service failed to deploy — check Render dashboard logs")
        print("   3. Network/CORS blocking local → Render connection")
        print("   4. Wrong MCP_URL in ai_agent.py")

asyncio.run(main())
