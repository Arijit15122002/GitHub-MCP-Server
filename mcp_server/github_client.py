import base64
import httpx
from mcp_server.config import GITHUB_TOKEN

BASE_URL = "https://api.github.com"


class GitHubClient:
    """
    A small helper that talks to the GitHub REST API.
    It reuses one HTTP connection for all requests to be efficient.
    """

    def __init__(self):
        # self._client will hold the open network connection (starts as None)
        self._client = None

    async def _get_client(self):
        """
        Create or reuse an httpx AsyncClient with authentication headers.
        """
        if self._client is None:
            headers = {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {GITHUB_TOKEN}",
                "X-GitHub-Api-Version": "2022-11-28",
            }
            self._client = httpx.AsyncClient(
                base_url=BASE_URL,
                headers=headers,
                timeout=30.0,
            )
        return self._client

    async def close(self):
        """
        Close the HTTP client when we are done (frees up network resources).
        """
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def get(self, path: str, params: dict | None = None):
        """
        Send a GET request to GitHub and return the parsed JSON response.
        """
        client = await self._get_client()
        response = await client.get(path, params=params)
        response.raise_for_status()
        return response.json()

    async def _post(self, path: str, json: dict | None = None):
        client = await self._get_client()
        response = await client.post(path, json=json)
        response.raise_for_status()
        return response.json()

    async def _put(self, path: str, json: dict | None = None):
        client = await self._get_client()
        response = await client.put(path, json=json)
        response.raise_for_status()
        return response.json()

    # --- Concrete API methods ---

    async def list_issues(self, owner: str, repo: str, state: str = "open", per_page: int = 30):
        """
        Get issues from a repository.
        Maps to: GET /repos/{owner}/{repo}/issues
        """
        path = f"/repos/{owner}/{repo}/issues"
        params = {"state": state, "per_page": per_page}
        return await self.get(path, params=params)

    async def get_issue(self, owner: str, repo: str, issue_number: int):
        """
        Get a single issue by its number.
        Maps to: GET /repos/{owner}/{repo}/issues/{issue_number}
        """
        path = f"/repos/{owner}/{repo}/issues/{issue_number}"
        return await self.get(path)

    async def list_labels(self, owner: str, repo: str):
        """
        Get all labels for a repository.
        Maps to: GET /repos/{owner}/{repo}/labels
        """
        path = f"/repos/{owner}/{repo}/labels"
        return await self.get(path)

    async def search_repositories(self, query: str, per_page: int = 10):
        """
        Search for repositories on GitHub.
        Maps to: GET /search/repositories
        """
        path = "/search/repositories"
        params = {"q": query, "per_page": per_page}
        return await self.get(path)

    async def create_issue(self, owner: str, repo: str, title: str, body: str, labels: list | None = None):
        """
        Create a new issue.
        Maps to: POST /repos/{owner}/{repo}/issues
        """
        path = f"/repos/{owner}/{repo}/issues"
        json_body = {"title": title, "body": body}
        if labels:
            json_body["labels"] = labels
        return await self._post(path, json=json_body)

    async def add_label(self, owner: str, repo: str, issue_number: int, label: str):
        """
        Add labels to an issue.
        Maps to: POST /repos/{owner}/{repo}/issues/{issue_number}/labels
        """
        path = f"/repos/{owner}/{repo}/issues/{issue_number}/labels"
        return await self._post(path, json=[label])

    async def create_or_update_file(self, owner: str, repo: str, path: str, content: str, message: str, branch: str = "main"):
        client = await self._get_client()
        url = f"/repos/{owner}/{repo}/contents/{path}"
        payload = {
            "message": message,
            "content": base64.b64encode(content.encode()).decode(),
            "branch": branch,
        }
        existing = await client.get(url, params={"ref": branch})
        if existing.status_code == 200:
            payload["sha"] = existing.json()["sha"]
        elif existing.status_code != 404:
            existing.raise_for_status()
        return await self._put(url, json=payload)

    async def create_branch(self, owner: str, repo: str, branch: str, from_branch: str = "main"):
        """
        Create a new branch.
        Maps to: POST /repos/{owner}/{repo}/git/refs
        """
        ref_data = await self.get(f"/repos/{owner}/{repo}/git/ref/heads/{from_branch}")
        sha = ref_data["object"]["sha"]
        return await self._post(f"/repos/{owner}/{repo}/git/refs", json={
            "ref": f"refs/heads/{branch}",
            "sha": sha
        })


    async def create_pull_request(self, owner: str, repo: str, title: str, head: str, base: str = "main", body: str = ""):
        """
        Create a pull request.
        Maps to: POST /repos/{owner}/{repo}/pulls
        """
        return await self._post(f"/repos/{owner}/{repo}/pulls", json={
            "title": title,
            "head": head,
            "base": base,
            "body": body
        })

    async def merge_pull_request(self, owner: str, repo: str, pr_number: int):
        """
        Merge a pull request.
        Maps to: PUT /repos/{owner}/{repo}/pulls/{pr_number}/merge
        """
        return await self._put(f"/repos/{owner}/{repo}/pulls/{pr_number}/merge", json={})

    # --- NEW: Repo file reading methods ---

    async def get_file_contents(self, owner: str, repo: str, path: str, ref: str = "main"):
        """
        Get the contents of a file from GitHub.
        Maps to: GET /repos/{owner}/{repo}/contents/{path}
        """
        path = f"/repos/{owner}/{repo}/contents/{path}"
        params = {"ref": ref}
        data = await self.get(path, params=params)
        content = base64.b64decode(data["content"]).decode()
        return {
            "path": data["path"],
            "content": content,
            "size": data.get("size"),
            "sha": data.get("sha"),
            "download_url": data.get("download_url")
        }

    async def list_repo_contents(self, owner: str, repo: str, ref: str = "main", path: str = ""):
        """
        List files and folders in a repo directory.
        Maps to: GET /repos/{owner}/{repo}/contents/{path}
        """
        list_path = f"/repos/{owner}/{repo}/contents/{path}" if path else f"/repos/{owner}/{repo}/contents"
        return await self.get(list_path, params={"ref": ref})

    async def get_git_tree(self, owner: str, repo: str, ref: str = "main", recursive: bool = True):
        """
        Get full recursive file tree of a repo.
        Maps to: GET /repos/{owner}/{repo}/git/trees/{ref}?recursive=1
        """
        return await self.get(
            f"/repos/{owner}/{repo}/git/trees/{ref}",
            params={"recursive": "1" if recursive else "0"}
        )
