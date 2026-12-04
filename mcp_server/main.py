from fastmcp import FastMCP
from mcp_server.config import GITHUB_TOKEN, PORT, is_configured
from mcp_server.tools.read_only import register_tools as register_read_tools
from mcp_server.tools.write import register_tools as register_write_tools
from mcp_server.github_client import GitHubClient

# Create the GitHub client once
_github = GitHubClient()

# Create the FastMCP server instance
mcp = FastMCP("github-mcp-server")


def main():
    """
    Entry point. Runs the MCP server with Streamable HTTP transport.
    """
    if not is_configured():
        print("ERROR: GITHUB_TOKEN is missing. Please set it in .env and try again.")
        return

    # Register read-only tools
    register_read_tools(mcp)
    print("Read-only tools registered: get_issues, get_issue, list_labels, search_repositories")

    # Register write tools
    register_write_tools(mcp)
    print("Write tools registered: create_issue, add_label, create_or_update_file, create_branch, create_pull_request, merge_pull_request")

    print(f"Starting MCP server on port {PORT}...")
    print(f"Endpoint: http://localhost:{PORT}/mcp")

    mcp.run(transport="streamable-http", host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
