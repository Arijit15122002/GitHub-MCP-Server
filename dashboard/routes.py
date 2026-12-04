from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pathlib import Path
from dashboard.database import get_metrics, get_recent_logs
import re

router = APIRouter()

# Load the HTML file once when the server starts
TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "dashboard.html"
HTML_TEMPLATE = TEMPLATE_PATH.read_text(encoding="utf-8")


def build_log_rows(logs: list) -> str:
    """Build HTML table rows from the log data."""
    rows = []
    for log in logs:
        status_class = "status-success" if log.get("success") == 1 else "status-failure"
        status_text = "Success" if log.get("success") == 1 else "Failed"
        expected = log.get("expected_tool") or "-"
        error = log.get("error_message") or "-"

        row = f"""
            <tr>
                <td>{log.get('created_at', '')}</td>
                <td>{log.get('tool_name', '')}</td>
                <td>{expected}</td>
                <td>{log.get('actual_tool', '')}</td>
                <td><span class="{status_class}">{status_text}</span></td>
                <td class="muted">{error}</td>
            </tr>
        """
        rows.append(row)
    return "\n".join(rows)


@router.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    metrics = get_metrics()
    logs = get_recent_logs()

    html = HTML_TEMPLATE

    # Replace metrics placeholders with real numbers
    html = html.replace("{{ metrics.total }}", str(metrics.get("total", 0)))
    html = html.replace("{{ metrics.successes }}", str(metrics.get("successes", 0)))
    html = html.replace("{{ metrics.failures }}", str(metrics.get("failures", 0)))
    html = html.replace("{{ metrics.correct_tool }}", str(metrics.get("correct_tool", 0)))
    html = html.replace("{{ metrics.wrong_tool }}", str(metrics.get("wrong_tool", 0)))

    # Replace the Jinja2 for-loop block with actual log rows
    loop_start = html.find("{% for log in logs %}")
    loop_end = html.find("{% endfor %}")

    if loop_start != -1 and loop_end != -1:
        loop_end = loop_end + len("{% endfor %}")
        log_rows = build_log_rows(logs)
        html = html[:loop_start] + log_rows + html[loop_end:]

    # Clean up any leftover Jinja2 syntax (conditionals, variables)
    html = re.sub(r"\{%.*?%\}", "", html, flags=re.DOTALL)
    html = re.sub(r"\{\{.*?\}\}", "-", html)

    return HTMLResponse(content=html)


@router.get("/api/metrics")
async def api_metrics():
    return JSONResponse(get_metrics())


@router.get("/api/logs")
async def api_logs():
    return JSONResponse(get_recent_logs())
