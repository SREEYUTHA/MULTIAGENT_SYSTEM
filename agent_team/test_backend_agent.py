
import json

from backend_agent import propose_backend
from technology_stack_planner import plan_technology_stack


idea = (
    "Build a personal task management application. "
    "Users can create tasks with a title, description, "
    "priority, and due date. They can view all tasks, "
    "update task details, mark tasks as completed, "
    "delete tasks, and filter tasks by completion status."
)

print("Generating technology stack plan...")

try:
    plan = plan_technology_stack(idea)
    technology_plan = plan.model_dump()

    print("\nTechnology plan generated successfully.")

    print("\nRequesting backend design...")

    proposal = propose_backend(
        idea,
        technology_plan
    )

    print("\n=== BACKEND AGENT PROPOSAL ===")
    print(json.dumps(proposal, indent=2))

    print("\nBackend agent completed successfully.")

except Exception as error:
    print(f"\nBackend agent failed: {error}")
