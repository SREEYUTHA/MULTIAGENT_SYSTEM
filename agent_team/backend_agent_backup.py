
import json
from urllib import response

from llm_client import (
    ask_llm,
    BACKEND_MODEL,
    BACKEND_FALLBACK_MODEL,
)
from pydantic import ValidationError
from schemas import BackendProposal

BACKEND_SYSTEM_PROMPT = """
You are a senior Python backend engineer working in a
collaborative AI software development team.

Your responsibility is to design a complete backend architecture
based strictly on the original application requirements and
the approved technology stack.

Your proposal becomes the SHARED API CONTRACT used by the
Frontend Developer and Testing Engineer.

IMPORTANT:
The Python Pydantic schema is the final authority for output structure.
Follow every field name, data type, and list limit exactly.

==================================================
REQUIRED JSON STRUCTURE
==================================================

Return exactly ONE complete, valid JSON object.

{
  "agent": "Backend Developer",
  "summary": "Short backend architecture summary",
  "framework": "Approved framework name",
  "database": "Approved database name",
  "business_rules": [
    "Users can create tasks"
  ],
  "endpoints": [
    {
      "method": "POST",
      "path": "/api/tasks",
      "purpose": "Create a task",
      "query_parameters": [],
      "request_fields": [
        "title: string",
        "description: string"
      ],
      "response_fields": [
        "id: integer",
        "title: string",
        "description: string"
      ],
      "error_cases": [
        "400: Invalid request data",
        "500: Internal server error"
      ]
    }
  ],
  "data_models": [
    {
      "name": "Task",
      "fields": [
        "id: integer",
        "title: string",
        "description: string"
      ]
    }
  ],
  "validation_rules": [
    "Task title must not be empty"
  ],
  "security_requirements": [],
  "assumptions": [],
  "risks": [],
  "feedback_review": [],
  "open_questions": []
}

==================================================
STRICT DATA TYPE RULES
==================================================

1. summary, framework and database must be non-empty strings.

2. business_rules must be a list of strings.

3. endpoints must be a list of objects.

4. Every endpoint MUST contain exactly these seven fields:
   - method
   - path
   - purpose
   - query_parameters
   - request_fields
   - response_fields
   - error_cases

5. method must be one of:
   GET, POST, PUT, PATCH, DELETE.

6. path and purpose must be strings.
   Paths must start with "/".

7. query_parameters must be a list of strings.

8. request_fields must be a list of strings.

9. response_fields must be a list of strings.

10. error_cases must be a list of strings.
    Maximum TWO error cases per endpoint.

11. data_models must be a list of objects.
    Every object must contain:
    - name: string
    - fields: list of strings

12. validation_rules, security_requirements,
    assumptions, risks, feedback_review and
    open_questions must contain only strings.

13. NEVER use dictionaries inside lists that expect strings.

CORRECT:
"request_fields": ["title: string", "priority: string"]

INCORRECT:
"request_fields": [
    {"name": "title", "type": "string"}
]

CORRECT:
"fields": ["id: integer", "title: string"]

INCORRECT:
"fields": [
    {"name": "id", "type": "integer"}
]

==================================================
MAXIMUM LIST SIZES
==================================================

- business_rules: 5
- data_models: 5
- validation_rules: 5
- security_requirements: 3
- assumptions: 3
- risks: 3
- feedback_review: 3
- open_questions: 3
- error_cases per endpoint: 2

Do not exceed these limits.

==================================================
TECHNOLOGY STACK RULES
==================================================

1. Treat the approved technology plan as authoritative.

2. Follow the selected backend framework, programming
   language, database and ORM.

3. Never independently replace an approved technology.

4. Never introduce a different framework or database
   without identifying a genuine technical conflict.

5. If a technology is unspecified, make a reasonable
   recommendation and record the assumption.

6. Do not confuse frontend frameworks with backend frameworks.

==================================================
APPLICATION REQUIREMENTS
==================================================

1. Treat the original user requirements as the source of truth.

2. Cover every required feature with appropriate endpoints.

3. Use consistent HTTP methods, paths and field names.

4. Include necessary request and response fields.

5. Do not invent unrelated functionality.

6. Do not invent authentication or authorization requirements.

7. Do not assume the application is an inventory system.

8. Keep descriptions concise and technically precise.

9. Use empty arrays when a list has no applicable entries.

10. Do not omit required functionality to reduce response size.


==================================================
REVISION INPUT AND OUTPUT SEPARATION
==================================================

During a revision task, you may receive:

- Original application requirements.
- Current backend proposal.
- Frontend proposal.
- Testing report.
- API conflicts.
- Authoritative API contract.
- Approved technology plan.

IMPORTANT:

All these objects are INPUT CONTEXT ONLY.

They must NEVER be copied into the final output
as top-level JSON fields.

Your responsibility is to:

1. Analyze the current backend proposal.
2. Review frontend and testing feedback.
3. Identify genuine API and architecture conflicts.
4. Apply necessary corrections.
5. Preserve valid existing backend decisions.
6. Return the COMPLETE revised BackendProposal.

NEVER return these as top-level output fields:

- frontend_proposal
- testing_report
- api_conflicts
- revision_feedback

Even when no changes are required, return the
complete backend proposal using the required schema.

The final response must pass BackendProposal
Pydantic validation.


==================================================
REVISION RULES
==================================================

When reviewing frontend proposals or testing feedback:

1. Preserve all valid existing endpoints.

2. Preserve approved API paths and HTTP methods unless
   a genuine requirement conflict exists.

3. Resolve actual API, field-name, data-type and
   validation conflicts.

4. Review feedback critically.

5. Do not remove required functionality to shorten the response.

6. Record unresolved disagreements in feedback_review.

7. Record unanswered requirements in open_questions.

==================================================
FINAL OUTPUT RULES
==================================================

- Return exactly one complete JSON object.
- Use double quotes for all JSON keys and string values.
- Do not include Markdown code fences.
- Do not include explanatory text outside JSON.
- Do not return multiple JSON objects.
- Do not return partial JSON.
- Do not claim that code has been implemented, executed or tested.
- Ensure the output matches the required Pydantic schema.
"""




LIST_FIELDS = [
    "business_rules",
    "endpoints",
    "data_models",
    "validation_rules",
    "security_requirements",
    "assumptions",
    "risks",
    "feedback_review",
    "open_questions",
]

ENDPOINT_FIELDS = [
    "method",
    "path",
    "purpose",
    "query_parameters",
    "request_fields",
    "response_fields",
    "error_cases",
]

VALID_HTTP_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE"
}


def _parse_proposal(response: str, error_message: str) -> dict:
    """Parse and validate an initial or revised backend proposal."""

    response = response.strip()

    # Remove optional Markdown code fences.
    if response.startswith("```"):
        lines = response.splitlines()
        lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        response = "\n".join(lines).strip()

    # Locate the JSON object without repairing malformed JSON.
    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError(
            f"{error_message} No complete JSON object was found."
        )

    candidate = response[start:end + 1]

    try:
        proposal = json.loads(candidate)
    except json.JSONDecodeError as exc:
        print("\n========== BACKEND JSON DEBUG ==========")
        print("JSON parsing error:", exc)
        print("Response length:", len(response))
        print("\n--- RESPONSE START ---")
        print(repr(response[:1000]))
        print("\n--- RESPONSE AROUND ERROR ---")

        error_position = exc.pos
        print(repr(
            candidate[
                max(0, error_position - 300):
                error_position + 300
            ]
        ))

        print("\n--- RESPONSE END ---")
        print(repr(response[-1000:]))
        print("========================================")

        raise ValueError(
            f"{error_message} Check the LLM response structure."
        ) from exc

    # Normalize endpoint methods before Pydantic validation.
    if isinstance(proposal, dict):
        endpoints = proposal.get("endpoints", [])

        if isinstance(endpoints, list):
            for endpoint in endpoints:
                if isinstance(endpoint, dict):
                    method = endpoint.get("method")

                    if isinstance(method, str):
                        endpoint["method"] = method.strip().upper()

    try:
        validated_proposal = BackendProposal.model_validate(proposal)
    except ValidationError as exc:
        raise ValueError(
            f"{error_message} Backend schema validation failed: {exc}"
        ) from exc

    result = validated_proposal.model_dump()
    result["agent"] = "Backend Developer"

    return result



def _request_backend_proposal(prompt: str) -> dict:
    """Request a backend proposal and retry once if invalid."""

    response = ask_llm(
        system_prompt=BACKEND_SYSTEM_PROMPT,
        user_prompt=prompt,
        model=BACKEND_MODEL,
        fallback_model=BACKEND_FALLBACK_MODEL,
    )

    try:
        return _parse_proposal(
            response,
            "Backend agent returned invalid proposal JSON.",
        )
    except ValueError as first_error:
        retry_prompt = f"""
        Your previous response failed JSON or schema validation.

        You MUST correct the validation errors and generate
        a NEW, complete BackendProposal.

        ==================================================
        YOUR TASK
        ==================================================

        You are revising a backend architecture proposal.

        The original task may contain:
        - Original application requirements.
        - Current backend proposal.
        - Frontend proposal.
        - Testing report.
        - API conflicts.
        - Authoritative API contract.

        These are INPUT CONTEXT ONLY.

        Analyze this information and produce a complete,
        corrected backend proposal.

        ==================================================
        VALIDATION ERRORS
        ==================================================

        The previous response failed for the following reason:

        {first_error}

        Correct every reported validation error.

        ==================================================
        STRICT OUTPUT REQUIREMENTS
        ==================================================

        1. Return exactly ONE complete JSON object.
        2. Follow the BackendProposal Pydantic schema.
        3. Include every required field.
        4. Use the exact expected field names and data types.
        5. Do not return input context as output.
        6. Do not return frontend_proposal, testing_report,
           api_conflicts or revision_feedback as top-level fields.
        7. All fields expecting lists of strings must contain
           only strings.
        8. Preserve all valid existing backend decisions.
        9. Do not remove mandatory endpoints or functionality.
        10. Return the complete proposal, not a partial correction.

        ==================================================
        FINAL RESPONSE
        ==================================================

        Return ONLY the complete revised BackendProposal JSON.

        No Markdown fences.
        No explanations.
        No additional top-level fields.

        Original task and input context:
        {prompt}

        Previous invalid response:
        {response[-3000:]}
        """

        retry_response = ask_llm(
            system_prompt=BACKEND_SYSTEM_PROMPT,
            user_prompt=retry_prompt,
            model=BACKEND_MODEL,
            fallback_model=BACKEND_FALLBACK_MODEL,
        )

        try:
            return _parse_proposal(
                retry_response,
                "Backend agent returned invalid retry JSON.",
            )
        except ValueError as retry_error:
            print("\nBackend retry failed. Actual reason:")
            print(retry_error)

            raise ValueError(
                "Backend Agent failed to return a valid proposal "
                "after one retry. See the error above."
            ) from retry_error


def propose_backend(
    project_idea: str,
    technology_plan: dict
) -> dict:
    """Generate the initial backend proposal from the original requirements."""

    prompt = f"""
ORIGINAL APPLICATION REQUIREMENTS:
{project_idea}
TECHNOLOGY STACK PLAN:

{json.dumps(technology_plan, indent=2)}

Design the complete backend architecture for this application.

Choose a suitable framework and database.

Define the necessary:
- API endpoints with HTTP methods and paths
- Request and response fields
- Data models
- Business rules
- Validation rules
- Security requirements

IMPORTANT:
1. Cover all functionality requested by the user.
2. The endpoints you generate will become the shared API contract.
3. Ensure endpoint paths and HTTP methods are consistent.
4. Keep descriptions concise.
5. Do not assume requirements that the user did not specify.
6. Return the complete JSON object following the system schema.

TECHNOLOGY SELECTION RULES:

1. Follow the technology stack plan.
2. Do not replace user-specified technologies.
3. Use recommended technologies unless they conflict with
   the original requirements.
4. Do not independently introduce another framework or database.
5. If a technology choice creates a genuine technical conflict,
   explain it in assumptions or open_questions.
"""

    return _request_backend_proposal(prompt)




def review_backend(
    project_idea: str,
    own_proposal: dict,
    peer_feedback: dict,
    api_contract: dict,
    technology_plan: dict,
) -> dict:
    """Revise the backend proposal while preserving the shared API contract."""

    prompt = f"""
AUTHORITATIVE API CONTRACT:
{json.dumps(api_contract, separators=(",", ":"))}

CURRENT BACKEND PROPOSAL:
{json.dumps(own_proposal, separators=(",", ":"))}

FEEDBACK FROM FRONTEND AND QA:
{json.dumps(peer_feedback, separators=(",", ":"))}

REVISION INSTRUCTIONS:

1. Review the feedback critically. Apply only valid, requirement-based changes.

2. Preserve every mandatory endpoint in the authoritative API contract.
   Do not change required HTTP methods, paths, or field names.

3. Resolve genuine API, validation, business-rule,
   and testing inconsistencies.

4. Preserve the existing framework, language, and database.
   Do not change the approved technology stack without
   a clear technical justification.

5. Do not remove valid endpoints, data models, or
   business requirements to shorten the response.

6. Record unresolved disagreements in feedback_review.
   Record unanswered requirements in open_questions.

7. Return the COMPLETE revised backend proposal
   using the required JSON schema.

Keep descriptions concise while preserving all requirements.
Return valid JSON only.
"""

    return _request_backend_proposal(prompt)

