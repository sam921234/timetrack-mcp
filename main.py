
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastmcp import FastMCP
import database as db

db.init_db()

# ---------- Step 1: Build the MCP server ----------

mcp = FastMCP("TimeTrack")


@mcp.tool
def log_time(
    employee_name: str,
    project: str,
    entry_date: str,
    hours: float,
    description: str = ""
) -> dict:
    """Log a time entry."""
    return db.log_time(
        employee_name, project, entry_date, hours, description
    )

@mcp.tool
def list_all_entries() -> list[dict]:
    """List all time entries stored in the database."""
    return db.list_all_entries()
    
@mcp.tool
def get_timesheet(
    employee_name: str,
    start_date: str = "",
    end_date: str = ""
) -> list[dict]:
    """Get one employee's timesheet, optionally filtered by date."""
    return db.get_timesheet(
        employee_name,
        start_date or None,
        end_date or None
    )


@mcp.tool
def get_project_summary(project: str) -> dict:
    """Get total hours logged against a project, broken down by employee."""
    return db.get_project_summary(project)


@mcp.tool
def list_projects() -> list[str]:
    """List all projects that have time entries."""
    return db.list_projects()

@mcp.tool
def list_all_entries() -> list[dict]:
    """List all time entries stored in the database."""
    return db.list_all_entries()

@mcp.resource("timesheet://projects")
def known_projects() -> list[str]:
    """Provide the list of known projects."""
    return db.list_projects()


@mcp.prompt
def generate_weekly_report(employee_name: str, week_start: str) -> str:
    """Guide the AI to build a structured weekly report."""

    return f"""Build a weekly report for {employee_name}, starting {week_start}.
1. Call get_timesheet with employee_name='{employee_name}', start_date='{week_start}'
2. Group the results by project
3. Present it as:
{{employee_name}} -- Week of {week_start}
[Project]: {{total hours for that project}}h
Total: {{sum of all hours}}h
If no entries are found for that week, say so plainly instead of inventing data."""


# Create the HTTP version of the MCP server
mcp_app = mcp.http_app(path="/")


# ---------- Step 2: Build the FastAPI application ----------

app = FastAPI(
    title="TimeTrack",
    lifespan=mcp_app.lifespan
)


class NewEntry(BaseModel):
    employee_name: str
    project: str
    entry_date: str
    hours: float
    description: str = ""


# ---------- Step 3: Create REST API endpoints ----------

@app.get("/api/entries")
def api_list_entries():
    return db.list_all_entries()


@app.post("/api/entries")
def api_log_entry(entry: NewEntry):
    return db.log_time(
        entry.employee_name,
        entry.project,
        entry.entry_date,
        entry.hours,
        entry.description
    )


# ---------- Step 4: Serve the website ----------

@app.get("/")
def serve_index():
    return FileResponse("static/index.html")


app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# ---------- Step 5: Mount the MCP server ----------

app.mount("/mcp", mcp_app)
