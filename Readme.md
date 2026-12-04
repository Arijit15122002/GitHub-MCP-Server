# GitHub MCP Server

A free-tier Model Context Protocol (MCP) server that wraps the GitHub REST API, plus an admin dashboard to evaluate AI tool selection (correct / wrong / failed).

## What It Does

Exposes GitHub repository data and write actions as MCP tools that AI agents (like Claude Desktop or custom agents) can call over Streamable HTTP.

## Tools

**Read-Only:**

- `get_issues` — List repository issues
- `get_issue` — Get a single issue by number
- `list_labels` — List repository labels
- `search_repositories` — Search GitHub repos

**Write (require `confirm: true`):**

- `create_issue` — Create a new issue
- `add_label` — Add a label to an issue
- `create_or_update_file` — Create or edit a file in the repo
- `create_branch` — Create a new Git branch
- `create_pull_request` — Open a pull request
- `merge_pull_request` — Merge a pull request

## Admin Dashboard

Visit `http://localhost:8001` to see:

- Total tool calls, successes, failures
- Correct vs. wrong tool selection
- Recent tool call history with error messages

## Tech Stack

- Python + FastMCP (MCP SDK)
- httpx (GitHub REST API client)
- FastAPI (dashboard)
- SQLite (eval logs, zero cost)
- Render (free hosting)

## Cost

$0.00/month

## Deployment

See `render.yaml` for Render deployment configuration. Set `GITHUB_TOKEN`, `PORT`, and `ALLOWED_REPOS` as environment variables.
