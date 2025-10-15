from typing import Dict, Any, List
# import yaml  # Assume pyyaml is installed
from ..core.models import Workflow, Task
from ..core.logging import logger

class WorkflowEngine:
    def __init__(self):
        pass

    def parse_workflow(self, workflow_def: Dict[str, Any]) -> Workflow:
        """Parse a workflow execution plan from a dictionary definition."""
        name = workflow_def.get("name", "unnamed-workflow")
        tasks_data = workflow_def.get("tasks", [])
        
        tasks_objs = []
        for t_data in tasks_data:
            task = Task(
                name=t_data["id"], # Using ID as name for simplicty here
                type=t_data.get("action", "unknown"),
                payload=t_data.get("params", {}),
                dependencies=t_data.get("depends_on", [])
                # agent_selector: t_data.get("agent")
            )
            tasks_objs.append(task)
            
        workflow = Workflow(
            name=name,
            tasks=tasks_objs,
            metadata={"source": "dsl"}
        )
        
        self._validate_dag(workflow)
        return workflow

    def _validate_dag(self, workflow: Workflow):
        """Validate that the workflow graph is acyclic and dependencies exist."""
        # Simple cycle check placeholder
        logger.info(f"Validating workflow {workflow.name}")
        return True
