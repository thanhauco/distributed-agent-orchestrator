import typer
import sys
from typing import Optional

app = typer.Typer()
agent_app = typer.Typer()
app.add_typer(agent_app, name="agent")
cluster_app = typer.Typer()
app.add_typer(cluster_app, name="cluster")
task_app = typer.Typer()
app.add_typer(task_app, name="task")

@app.callback()
def main():
    """
    Distributed Agent Orchestration System CLI
    """

@agent_app.command("list")
def list_agents(type: Optional[str] = None):
    """List active agents."""
    print(f"Listing agents" + (f" of type {type}" if type else ""))
    # In real app: call API

@agent_app.command("logs")
def agent_logs(agent_id: str):
    """View logs for a specific agent."""
    print(f"Fetching logs for {agent_id}...")

@cluster_app.command("status")
def cluster_status():
    """Show cluster health and status."""
    print("Cluster status: HEALTHY")
    print("Nodes: 3")
    print("Agents: 15")

@task_app.command("submit")
def submit_task(name: str, payload: str):
    """Submit a new task."""
    print(f"Submitting task '{name}' with payload: {payload}")

if __name__ == "__main__":
    app()
