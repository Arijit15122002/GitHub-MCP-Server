import os
from dotenv import load_dotenv

# Step 1: Load variables from the .env file into the operating system environment
load_dotenv()

# Step 2: Read each variable we need, with safe defaults
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
PORT = int(os.getenv("PORT", "8000"))
ALLOWED_REPOS_STR = os.getenv("ALLOWED_REPOS", "")


def get_allowed_repos():
    """
    Turn the comma-separated string from .env into a Python list.
    Example: "user/repo1,user/repo2" -> ["user/repo1", "user/repo2"]
    """
    if not ALLOWED_REPOS_STR:
        return []
    return [repo.strip() for repo in ALLOWED_REPOS_STR.split(",") if repo.strip()]


def is_configured():
    """
    Return True if we have the minimum required settings (GitHub token).
    """
    return bool(GITHUB_TOKEN)
