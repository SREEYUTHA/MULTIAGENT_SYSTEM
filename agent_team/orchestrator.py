import json

from workflow_graph import team_graph


def display_agent(title: str, proposal: dict) -> None:
    print(f"\n{'=' * 12} {title} {'=' * 12}")
    print(json.dumps(proposal, indent=2, ensure_ascii=False))


def run_orchestrator() -> None:

    print("\n=== AI SOFTWARE DEVELOPMENT TEAM ===")

    # Define the application idea directly here.
    project_idea = """
## 14. Live Grocery Pricing and Quantity-Based Cost Calculation

Add live or recently retrieved online grocery pricing to the application.

### Product Pricing
- Retrieve product prices from the selected external grocery API or authorized retailer API.
- Display the price, currency, retailer/source and package size whenever available.
- Display the last price retrieval or update timestamp.
- Clearly distinguish live prices from cached or manually entered prices.
- Never invent prices or display hardcoded sample prices as real online prices.

### Quantity-Based Price Calculation

Allow users to select the quantity they want to purchase.

Examples:
- 1 kg rice
- 2 kg rice
- 500 g sugar
- 2 litres milk
- 12 eggs

Calculate the estimated cost using the product's actual package price and package quantity.

Formula:

Estimated Cost = (Selected Quantity / Package Quantity) × Package Price

Requirements:
- Support compatible units such as g/kg and ml/litre.
- Handle products sold in fixed packages, such as packets, bottles and egg trays.
- For indivisible packages, calculate the required number of packages using appropriate rounding.
- Do not assume that different products have interchangeable measurement units.
- Display an error or request clarification if the product's package size or unit is unavailable.

### Shopping Cart Price Summary

For every cart item, display:
- Product name
- Selected quantity
- Unit
- Online package price
- Estimated item cost
- Retailer/source
- Price last updated timestamp

Display:
- Estimated subtotal for all cart items.
- A clear indication when some prices are unavailable.
- A warning that online prices may change before purchase.

### Backend Requirements

Create suitable price calculation and normalization services.

The backend must calculate prices using validated product and package information rather than trusting totals submitted by the frontend.

Add appropriate tests for:
- Kilogram to gram conversion.
- Litre to millilitre conversion.
- Multiple package calculations.
- Fractional quantities.
- Fixed-package rounding.
- Missing price information.
- Missing package size.
- Invalid or incompatible measurement units.

Do not introduce payment processing or checkout functionality. These are estimates for grocery planning only.
"""

    # print("\nProject idea:")
    # print(project_idea)

    try:
        print("\nStarting the LangGraph workflow...")

        result = team_graph.invoke({
            "project_idea": project_idea
        })

        display_agent(
            "SHARED API CONTRACT",
            result.get("api_contract", {}),
        )

        display_agent(
            "INITIAL FRONTEND PROPOSAL",
            result.get("frontend", {}),
        )

        display_agent(
            "INITIAL BACKEND PROPOSAL",
            result.get("backend", {}),
        )

        display_agent(
            "INITIAL QA REVIEW",
            result.get("testing", {}),
        )

        display_agent(
            "REVISED FRONTEND DESIGN",
            result.get("revised_frontend", {}),
        )

        display_agent(
            "REVISED BACKEND DESIGN",
            result.get("revised_backend", {}),
        )

        display_agent(
            "FINAL QA REVIEW",
            result.get("final_testing", {}),
        )

        api_conflicts = result.get("api_conflicts", [])

        print("\n=== API CONTRACT VALIDATION ===")

        if api_conflicts:
            for conflict in api_conflicts:
                print(f"- {conflict}")
        else:
            print("No API method/path conflicts detected.")

        print("\n=== DESIGN READINESS CHECK ===")

        invalid_fields = result.get("invalid_fields", [])
        blockers = result.get("blockers", [])
        conflicts = result.get("all_conflicts", [])

        if invalid_fields:
            print("\nInvalid or missing QA fields:")
            for field in invalid_fields:
                print(f"- {field}")

        if blockers:
            print("\nBlockers:")
            for blocker in blockers:
                print(f"- {blocker}")

        if conflicts:
            print("\nFrontend/backend and API conflicts:")
            for conflict in conflicts:
                print(f"- {conflict}")

        if result.get("outcome") == "approved":

            print("\n=== APPLICATION GENERATED SUCCESSFULLY ===")
            print("The design passed QA and code generation completed.")

            project_path = result.get("generated_project_path")
            project_name = result.get("project_name")
            generated_files = result.get("generated_files", [])

            print(f"\nProject name: {project_name}")
            print(f"Project location: {project_path}")

            print(f"\nGenerated files ({len(generated_files)}):")

            for file in generated_files:
                path = file.get("path") if isinstance(file, dict) else file
                print(f"  - {path}")

            print("\nREADME.md contains setup and run instructions.")
            print("\nNote: Generated code has not been executed or tested.")

        else:

            print("\n=== DESIGN NOT APPROVED ===")
            print("Resolve the reported issues before proceeding.")
            print("No application files were generated.")

    except Exception as exc:

        print("\nThe orchestration workflow failed.")
        print(f"Error type: {type(exc).__name__}")
        print(f"Error details: {exc}")

        print(
            "\nCheck the agent response, graph state, "
            "and API contract validator."
        )


if __name__ == "__main__":
    run_orchestrator()
