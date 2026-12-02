
import json

from frontend_agent import _parse_frontend_json


api_requirement = {
    "method": "GET",
    "path": "/api/products",
    "purpose": "List products",
    "query_parameters": [],
    "request_fields": [],
    "response_fields": ["id", "name", "price"],
    "error_cases": ["500: Internal server error"],
}

api_contract = {
    "requirements": [api_requirement]
}

sample = {
    "summary": "Inventory interface",
    "framework": "React",
    "pages": [],
    "components": [],
    "user_workflows": [],
    "api_requirements": [
        {
            **api_requirement,
            "method": "get",
        }
    ],
    "accessibility": [],
    "assumptions": [],
    "risks": [],
    "feedback_review": [],
    "open_questions": [],
}

result = _parse_frontend_json(
    json.dumps(sample),
    api_contract,
)

print("Parser test passed!")
print("Normalized API:", result["api_requirements"][0])
