
import json

from technology_stack_planner import plan_technology_stack
from backend_agent import propose_backend
from frontend_agent import propose_frontend
from schemas import SharedAPIContract


idea = (
    "Build a chicken shop inventory management system "
    "to track chicken, fish, prawns, stock quantities, "
    "purchase prices, and selling prices."
)


def build_shared_api_contract(endpoints):
    """Build the shared API contract from backend endpoints."""

    requirements = [
        {
            key: endpoint[key]
            for key in [
                "method",
                "path",
                "purpose",
                "query_parameters",
                "request_fields",
                "response_fields",
                "error_cases",
            ]
        }
        for endpoint in endpoints
    ]

    return SharedAPIContract(
        requirements=requirements
    ).model_dump()


if __name__ == "__main__":

    try:
        # Step 1: Generate technology stack plan.
        print("\n[1] Generating technology stack plan...")

        plan = plan_technology_stack(idea)
        technology_plan = plan.model_dump()

        print("Technology plan generated successfully.")

        # Step 2: Generate backend proposal.
        print("\n[2] Generating backend proposal...")

        backend = propose_backend(
            idea,
            technology_plan
        )

        print("Backend proposal generated successfully.")

        # Step 3: Build shared API contract.
        print("\n[3] Building shared API contract...")

        api_contract = build_shared_api_contract(
            backend["endpoints"]
        )

        print("API contract generated successfully.")

        # Step 4: Generate frontend proposal.
        print("\n[4] Requesting frontend design...")

        frontend = propose_frontend(
            idea,
            api_contract,
            technology_plan
        )

        print("\n=== FRONTEND AGENT PROPOSAL ===")
        print(json.dumps(frontend, indent=2))

        print("\nFrontend agent completed successfully.")

    except Exception as error:
        print(f"\nFrontend agent failed: {error}")
