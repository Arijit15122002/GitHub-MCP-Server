from fastapi import FastAPI
from dashboard.routes import router

app = FastAPI(title="MCP Admin Dashboard")

# Include all routes defined in routes.py
app.include_router(router)
