
import json
import re

from llm_client import ask_llm, PLANNER_MODEL
from schemas import (
    TechnologyChoice,
    TechnologyStackPlan,
    ExplicitTechnologyRequirements,
)


# Known technology names and common aliases.
# This list can be extended as we add framework support.

FRONTEND_TECHNOLOGIES = {
    "vue.js": ("Vue.js", "JavaScript"),
    "vue": ("Vue.js", "JavaScript"),
    "react": ("React", "JavaScript"),
    "angular": ("Angular", "TypeScript"),
    "svelte": ("Svelte", "JavaScript"),
    "next.js": ("Next.js", "JavaScript"),
    "nextjs": ("Next.js", "JavaScript"),
    "html": ("HTML", "HTML"),
    "vanilla javascript": ("HTML + Vanilla JavaScript", "JavaScript"),
}

BACKEND_TECHNOLOGIES = {
    "fastapi": ("FastAPI", "Python"),
    "flask": ("Flask", "Python"),
    "django": ("Django", "Python"),
    "express.js": ("Express.js", "JavaScript"),
    "express": ("Express.js", "JavaScript"),
    "spring boot": ("Spring Boot", "Java"),
    "asp.net": ("ASP.NET", "C#"),
    "laravel": ("Laravel", "PHP"),
    "nestjs": ("NestJS", "TypeScript"),
}

DATABASE_TECHNOLOGIES = {
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "sqlite": "SQLite",
    "redis": "Redis",
}


TECHNOLOGY_PLANNER_SYSTEM_PROMPT = """
You are a senior software architect responsible for selecting a practical, cost-effective technology stack for software projects.

Analyze the complete project description and return a concise, valid technology plan.

### 1. Requirement Analysis
Identify:
- Explicitly requested technologies, languages, frameworks, libraries and tools.
- Version requirements, database and infrastructure needs.
- Technical constraints, preferences, ambiguities and missing information.

Preserve explicitly requested technology names, languages and versions exactly. Do not silently replace them, including custom or unfamiliar technologies.

### 2. Explicit Requirements
Record every user-specified technology in `explicit_requirements.technologies`.

For each explicit technology:
- `selection_source`: `"user_specified"`
- `recommendation_type`: `"essential"`
- Preserve its name, category, version and language.
- Provide one short sentence explaining the selection.
- Do not provide lengthy technical analysis.

Every explicit technology must also appear in the final `technologies` list.

### 3. Recommendations
Recommend only technologies needed or genuinely useful for unspecified requirements.

For AI-selected technologies:
- `selection_source`: `"recommended"`
- `recommendation_type`: `"essential"`, `"recommended"` or `"optional"`.

Preserve explicit programming languages. For example, React with TypeScript must use TypeScript, not JavaScript.

Avoid unnecessary dependencies, duplicate technologies, multiple alternatives and over-engineering.

Do not automatically add Docker, deployment, CI/CD, authentication or monitoring tools unless justified by the project.

### 4. Database and Validation Rules
Set `database_requirement` to exactly one of:
- `"required"`
- `"not_required"`
- `"unspecified"`

Respect explicit database exclusions. Never recommend a database when the user says one is not required.

If requirements conflict or essential information is missing, add concise `clarification_questions` and set the appropriate status:
- `"ready"`
- `"needs_clarification"`

Avoid duplicate entries. Do not invent versions or silently substitute technologies.

### 5. Output Rules

- Do not explain your internal reasoning.
- Do not compare multiple technology alternatives.
- Do not repeat information already present in the project requirements.
- Make straightforward technology decisions directly.
- Prefer concise, deterministic output.
Return ONLY valid JSON matching this exact structure:

{
  "technologies": [
    {
      "name": "Technology name",
      "category": "Technology category",
      "version": null,
      "language": null,
      "selection_source": "recommended",
      "recommendation_type": "essential",
      "reason": "Brief reason."
    }
  ],
  "explicit_requirements": {
    "technologies": [],
    "constraints": [],
    "database_requirement": "unspecified"
  },
  "assumptions": [],
  "clarification_questions": [],
  "status": "ready"
}

Requirements:
- Every technology object must contain all seven fields.
- Include only essential technologies.
- Normally include no more than 5 technologies.
- Keep each reason to 1–2 sentences.
- Keep assumptions and questions brief.
- Use empty lists when there are no entries.
- Do not return old top-level fields such as `frontend`, `backend`, `database` or `additional_technologies`.
- Do not include Markdown fences, explanations, tutorials, code or implementation steps outside the JSON.
"""


def find_explicit_technology(text: str, technologies: dict):
    """Find an explicitly mentioned technology from a known alias list."""

    text = text.lower()

    for alias, details in technologies.items():
        pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"

        if re.search(pattern, text):
            if isinstance(details, tuple):
                return details[0], details[1]

            return details, None

    return None

"""
def extract_explicit_requirements(
    project_idea: str,
) -> ExplicitTechnologyRequirements:
    frontend = find_explicit_technology(
        project_idea, FRONTEND_TECHNOLOGIES
    )

    backend = find_explicit_technology(
        project_idea, BACKEND_TECHNOLOGIES
    )

    database = find_explicit_technology(
        project_idea, DATABASE_TECHNOLOGIES
    )

    lower_idea = project_idea.lower()

    no_database_phrases = [
        "no database",
        "database is not required",
        "database is not needed",
        "without a database",
        "does not require a database",
    ]

    database_required_phrases = [
        "database is required",
        "database is needed",
        "must use a database",
    ]

    if database:
        database_requirement = "required"
    elif any(
        phrase in lower_idea for phrase in no_database_phrases
    ):
        database_requirement = "not_required"
    elif any(
        phrase in lower_idea for phrase in database_required_phrases
    ):
        database_requirement = "required"
    else:
        database_requirement = "unspecified"

    return ExplicitTechnologyRequirements(
        frontend=frontend[0] if frontend else None,
        backend=backend[0] if backend else None,
        database=database[0] if database else None,
        database_requirement=database_requirement,
    )

"""
def parse_json_response(response: str) -> dict:
    """Extract a JSON object from the LLM response."""

    response = response.strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response,
        flags=re.IGNORECASE,
    ).strip()

    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError("Technology planner returned no valid JSON object.")

    return json.loads(response[start:end + 1])



def enforce_explicit_requirements(
    plan: TechnologyStackPlan,
    explicit: ExplicitTechnologyRequirements,
) -> TechnologyStackPlan:
    """Ensure the final plan preserves explicit user choices."""

    updates = {}

    if explicit.frontend:
        frontend_details = find_explicit_technology(
            explicit.frontend, FRONTEND_TECHNOLOGIES
        )

        updates["frontend"] = TechnologyChoice(
            name=explicit.frontend,
            language=frontend_details[1] if frontend_details else None,
            selection_source="user_specified",
            recommendation_type="essential",
            reason="Explicitly requested by the user.",
        )

    if explicit.backend:
        backend_details = find_explicit_technology(
            explicit.backend, BACKEND_TECHNOLOGIES
        )

        updates["backend"] = TechnologyChoice(
            name=explicit.backend,
            language=backend_details[1] if backend_details else None,
            selection_source="user_specified",
            recommendation_type="essential",
            reason="Explicitly requested by the user.",
        )

    if explicit.database:
        updates["database"] = TechnologyChoice(
            name=explicit.database,
            selection_source="user_specified",
            recommendation_type="essential",
            reason="Explicitly requested by the user.",
        )

    elif explicit.database_requirement == "not_required":
        updates["database"] = None

    updates["explicit_requirements"] = explicit

    return plan.model_copy(update=updates)


def validate_explicit_requirements(
    plan: TechnologyStackPlan
) -> TechnologyStackPlan:

    final_technologies = list(plan.technologies)

    for explicit in plan.explicit_requirements.technologies:

        if explicit.selection_source != "user_specified":
            raise ValueError(
                f"Explicit technology '{explicit.name}' "
                "must have selection_source='user_specified'."
            )

        existing = next(
            (
                tech for tech in final_technologies
                if tech.name.casefold().strip()
                == explicit.name.casefold().strip()
            ),
            None
        )

        if existing is None:
            final_technologies.append(explicit)

        elif existing != explicit:
            final_technologies.remove(existing)
            final_technologies.append(explicit)

    names = [
        tech.name.casefold().strip()
        for tech in final_technologies
    ]

    if len(names) != len(set(names)):
        raise ValueError("Duplicate technologies found in the stack.")

    return plan.model_copy(
        update={"technologies": final_technologies}
    )

def normalize_explicit_technologies(parsed_response):
    technologies = parsed_response.get("technologies", [])

    explicit = parsed_response.get("explicit_requirements", {})
    explicit_technologies = explicit.get("technologies", [])

    technology_lookup = {
        item["name"].casefold(): item
        for item in technologies
        if isinstance(item, dict) and item.get("name")
    }

    normalized = []

    for item in explicit_technologies:

        if isinstance(item, str):
            matched = technology_lookup.get(item.casefold())

            if not matched:
                raise ValueError(
                    f"Explicit technology '{item}' was not found "
                    "in the technology plan."
                )

            item = matched.copy()

        elif isinstance(item, dict):
            # Start with the full technology details, if available.
            matched = technology_lookup.get(
                item.get("name", "").casefold(), {}
            )
            item = {**matched, **item}

        else:
            raise ValueError(
                f"Invalid explicit technology format: {item}"
            )

        # Explicitly requested technologies must be marked accordingly.
        item["selection_source"] = "user_specified"
        item["recommendation_type"] = "essential"

        # Preserve the LLM's reason when provided.
        if not item.get("reason", "").strip():
            item["reason"] = "Explicitly requested by the user."

        normalized.append(item)

    explicit["technologies"] = normalized
    parsed_response["explicit_requirements"] = explicit

    return parsed_response

def plan_technology_stack(
    project_idea: str,
) -> TechnologyStackPlan:
    """
    Understand project requirements and generate a technology
    stack using one LLM call.
    """

    if not project_idea or not project_idea.strip():
        raise ValueError("Project idea cannot be empty.")

    try:
        # Step 1: Send the complete project idea to the LLM.
        response = ask_llm(
            system_prompt=TECHNOLOGY_PLANNER_SYSTEM_PROMPT,
            user_prompt=f"""
Analyse the following project requirements.

Identify explicitly requested technologies,
technical constraints and unspecified components.

Recommend technologies only where necessary.

PROJECT REQUIREMENTS:

{project_idea}

Return the complete technology stack using the required JSON structure.
""",
        model=PLANNER_MODEL,
        )

        # Step 2: Parse the LLM response.
        parsed_response = parse_json_response(response)

        parsed_response = normalize_explicit_technologies(
            parsed_response
        )

        print("\n========== RAW LLM JSON RESPONSE ==========")
        print(json.dumps(parsed_response, indent=4))

        # Step 3: Validate the response using Pydantic.
        plan = TechnologyStackPlan.model_validate(parsed_response)

        # Step 4: Enforce explicit user requirements.
        plan = validate_explicit_requirements(plan)

    except Exception as exc:
        raise ValueError(
            f"Technology stack planning failed: {exc}"
        ) from exc

    print("\n=== TECHNOLOGY STACK PLAN ===")
    print(plan.model_dump_json(indent=2))

    return plan



