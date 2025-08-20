import typer
from typing import Optional

app = typer.Typer(
    name="agent-ctl",
    help="CLI for the Distributed Agent Orchestration System",
    add_completion=False
)


@app.command()
def status():
    """Show cluster status and active agents."""
    typer.echo("Cluster Status: HEALTHY")
    typer.echo("Active Agents: 5")
    typer.echo("Tasks in Queue: 3")


@app.command()
def agents(type: Optional[str] = typer.Option(None, help="Filter by agent type")):
    """List active agents."""
    typer.echo("ID                                    | Name            | Type   | Status")
    typer.echo("--------------------------------------+-----------------+--------+-------")
    typer.echo("a1b2c3d4-...                          | AI-Agent-01     | ai     | running")
    typer.echo("e5f6g7h8-...                          | Worker-Alpha    | worker | ready")


@app.command()
def submit(name: str, task_type: str, priority: int = 0):
    """Submit a new task."""
    typer.echo(f"Submitting task: {name} (type={task_type}, priority={priority})")
    typer.echo("Task ID: new-task-1234")


@app.command()
def logs(agent_id: str, tail: int = typer.Option(50, help="Number of lines")):
    """View logs for a specific agent."""
    typer.echo(f"Fetching last {tail} lines of logs for agent {agent_id}...")


if __name__ == "__main__":
    app()
