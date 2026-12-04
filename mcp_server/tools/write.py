from mcp_server.github_client import GitHubClient
from mcp_server.eval_logger import log_tool_call
from mcp_server.config import get_allowed_repos

_github = GitHubClient()


def _check_repo(owner: str, repo: str):
    allowed = get_allowed_repos()
    target = f"{owner}/{repo}"
    if target not in allowed:
        raise PermissionError(f"Repo {target} not in ALLOWED_REPOS. Allowed: {allowed}")


def _require_confirm(confirm: bool, action: str):
    if not confirm:
        raise PermissionError(f"Safety: {action} requires confirm=True. Re-run with confirm=True to proceed.")


def _log(tool_name: str, args: dict, success: bool, error: str | None = None):
    log_tool_call(tool_name=tool_name, args=args, success=success, error_message=error)


def register_tools(mcp):

    @mcp.tool
    async def create_issue(owner: str, repo: str, title: str, body: str, labels: list[str] | None = None, confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "create_issue")
        try:
            data = await _github.create_issue(owner, repo, title, body, labels or [])
            _log("create_issue", {"owner": owner, "repo": repo, "title": title}, True)
            return data
        except Exception as e:
            _log("create_issue", {"owner": owner, "repo": repo, "title": title}, False, str(e))
            raise

    @mcp.tool
    async def add_label(owner: str, repo: str, issue_number: int, label: str, confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "add_label")
        try:
            data = await _github.add_label(owner, repo, issue_number, label)
            _log("add_label", {"owner": owner, "repo": repo, "issue_number": issue_number, "label": label}, True)
            return data
        except Exception as e:
            _log("add_label", {"owner": owner, "repo": repo, "issue_number": issue_number, "label": label}, False, str(e))
            raise

    @mcp.tool
    async def create_or_update_file(owner: str, repo: str, path: str, content: str, message: str, branch: str = "main", confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "create_or_update_file")
        try:
            data = await _github.create_or_update_file(owner, repo, path, content, message, branch)
            _log("create_or_update_file", {"owner": owner, "repo": repo, "path": path}, True)
            return data
        except Exception as e:
            _log("create_or_update_file", {"owner": owner, "repo": repo, "path": path}, False, str(e))
            raise

    @mcp.tool
    async def create_branch(owner: str, repo: str, branch: str, from_branch: str = "main", confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "create_branch")
        try:
            data = await _github.create_branch(owner, repo, branch, from_branch)
            _log("create_branch", {"owner": owner, "repo": repo, "branch": branch}, True)
            return data
        except Exception as e:
            _log("create_branch", {"owner": owner, "repo": repo, "branch": branch}, False, str(e))
            raise

    @mcp.tool
    async def create_pull_request(owner: str, repo: str, title: str, head: str, base: str = "main", body: str = "", confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "create_pull_request")
        try:
            data = await _github.create_pull_request(owner, repo, title, head, base, body)
            _log("create_pull_request", {"owner": owner, "repo": repo, "title": title}, True)
            return data
        except Exception as e:
            _log("create_pull_request", {"owner": owner, "repo": repo, "title": title}, False, str(e))
            raise

    @mcp.tool
    async def merge_pull_request(owner: str, repo: str, pr_number: int, confirm: bool = False):
        _check_repo(owner, repo)
        _require_confirm(confirm, "merge_pull_request")
        try:
            data = await _github.merge_pull_request(owner, repo, pr_number)
            _log("merge_pull_request", {"owner": owner, "repo": repo, "pr_number": pr_number}, True)
            return data
        except Exception as e:
            _log("merge_pull_request", {"owner": owner, "repo": repo, "pr_number": pr_number}, False, str(e))
            raise
