from mcp_server.github_client import GitHubClient
from mcp_server.eval_logger import log_tool_call

# One shared GitHub client reused by all tools in this module.
# We create it once so we don't open a new network connection for every call.
_github = GitHubClient()


def register_tools(mcp):
    """
    Register read-only MCP tools with the FastMCP server instance.
    
    The caller (main.py) passes in the FastMCP object, and we attach
    our functions to it using the @mcp.tool decorator.
    """

    @mcp.tool
    async def get_issues(owner: str, repo: str, state: str = "open", limit: int = 30):
        """
        Fetch issues from a GitHub repository.

        Args:
            owner: The username or organization that owns the repo.
            repo: The repository name.
            state: "open", "closed", or "all". Defaults to "open".
            limit: Maximum number of issues to return. Defaults to 30.

        Returns:
            A list of issue dictionaries from GitHub.
        """
        try:
            data = await _github.list_issues(owner, repo, state=state, per_page=limit)
            log_tool_call(
                tool_name="get_issues",
                args={"owner": owner, "repo": repo, "state": state, "limit": limit},
                success=True,
            )
            return data
        except Exception as e:
            log_tool_call(
                tool_name="get_issues",
                args={"owner": owner, "repo": repo, "state": state, "limit": limit},
                success=False,
                error_message=str(e),
            )
            raise

    @mcp.tool
    async def get_issue(owner: str, repo: str, issue_number: int):
        """
        Get a single issue by its number.

        Args:
            owner: The username or organization that owns the repo.
            repo: The repository name.
            issue_number: The issue number.

        Returns:
            A single issue dictionary from GitHub.
        """
        try:
            data = await _github.get_issue(owner, repo, issue_number)
            log_tool_call(
                tool_name="get_issue",
                args={"owner": owner, "repo": repo, "issue_number": issue_number},
                success=True,
            )
            return data
        except Exception as e:
            log_tool_call(
                tool_name="get_issue",
                args={"owner": owner, "repo": repo, "issue_number": issue_number},
                success=False,
                error_message=str(e),
            )
            raise

    @mcp.tool
    async def list_labels(owner: str, repo: str):
        """
        List all labels for a GitHub repository.

        Args:
            owner: The username or organization that owns the repo.
            repo: The repository name.

        Returns:
            A list of label dictionaries from GitHub.
        """
        try:
            data = await _github.list_labels(owner, repo)
            log_tool_call(
                tool_name="list_labels",
                args={"owner": owner, "repo": repo},
                success=True,
            )
            return data
        except Exception as e:
            log_tool_call(
                tool_name="list_labels",
                args={"owner": owner, "repo": repo},
                success=False,
                error_message=str(e),
            )
            raise

    @mcp.tool
    async def search_repositories(query: str, limit: int = 10):
        """
        Search for repositories on GitHub.

        Args:
            query: Search keywords (e.g., "python mcp server").
            limit: Maximum number of results. Defaults to 10.

        Returns:
            A list of repository dictionaries from GitHub search.
        """
        try:
            data = await _github.search_repositories(query, per_page=limit)
            log_tool_call(
                tool_name="search_repositories",
                args={"query": query, "limit": limit},
                success=True,
            )
            return data
        except Exception as e:
            log_tool_call(
                tool_name="search_repositories",
                args={"query": query, "limit": limit},
                success=False,
                error_message=str(e),
            )
            raise
