import asyncio
import json
from mcp import Client

async def main():
    MCP_URL = "http://localhost:8000/mcp"
    OWNER = "Arijit15122002"
    REPO = "Elysian"

    print(f"🔗 Connecting to MCP server at {MCP_URL}...\n")

    async with Client(MCP_URL) as client:
        # 1. List available tools
        tools = await client.list_tools()
        tool_names = [t.name for t in tools.tools]
        print("📋 Available tools:")
        for name in tool_names:
            print(f"   - {name}")

        # Check required tools exist
        required = ["list_repo_files", "get_file_contents"]
        missing = [t for t in required if t not in tool_names]
        if missing:
            print(f"\n❌ Missing tools: {missing}")
            print("🔧 Restart the MCP server after updating read_only.py and github_client.py")
            return

        # 2. Test list_repo_files
        print(f"\n--- Testing list_repo_files for {OWNER}/{REPO} ---")
        try:
            result = await client.call_tool("list_repo_files", {
                "owner": OWNER,
                "repo": REPO,
                "ref": "main"
            })

            # Extract data from MCP result
            if hasattr(result, "structured_content") and result.structured_content:
                data = result.structured_content
            else:
                text = str(result)
                start = text.find("{")
                end = text.rfind("}") + 1
                data = json.loads(text[start:end]) if start != -1 else {}

            files = data.get("files", [])
            print(f"✅ Found {data.get('total', len(files))} files in repo")
            print("📄 First 10 files:")
            for f in files[:10]:
                print(f"   - {f.get('path')} ({f.get('size', '?')} bytes)")

            # Filter UI files
            ui_files = [f for f in files if f.get("path", "").lower().endswith((".html", ".css", ".js"))]
            print(f"\n🎨 UI files found: {len(ui_files)}")
            for f in ui_files[:5]:
                print(f"   - {f.get('path')}")

        except Exception as e:
            print(f"❌ list_repo_files failed: {e}")
            return

        # 3. Test get_file_contents on the first UI file (if any)
        if ui_files:
            first_ui = ui_files[0]["path"]
            print(f"\n--- Testing get_file_contents for '{first_ui}' ---")
            try:
                content_result = await client.call_tool("get_file_contents", {
                    "owner": OWNER,
                    "repo": REPO,
                    "path": first_ui,
                    "ref": "main"
                })

                if hasattr(content_result, "structured_content") and content_result.structured_content:
                    cdata = content_result.structured_content
                else:
                    text = str(content_result)
                    start = text.find("{")
                    end = text.rfind("}") + 1
                    cdata = json.loads(text[start:end]) if start != -1 else {}

                content = cdata.get("content", "")
                print(f"✅ Read {first_ui} ({len(content)} characters)")
                print("🔍 First 300 characters:")
                print(content[:300])
                print("...")

            except Exception as e:
                print(f"❌ get_file_contents failed: {e}")

    print("\n✅ Test complete!")

if __name__ == "__main__":
    asyncio.run(main())
