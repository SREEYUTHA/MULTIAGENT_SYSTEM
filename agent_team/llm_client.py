
import os
import time

from dotenv import load_dotenv
from openai import (
    OpenAI,
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    InternalServerError,
    APIStatusError,
)


# --------------------------------------------------
# 1. LOAD CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

BASE_URL = os.getenv(
    "OMNIROUTE_BASE_URL",
    "http://localhost:20128/v1"
)

API_KEY = os.getenv("OMNIROUTE_API_KEY")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434/v1"
)

OLLAMA_API_KEY = os.getenv(
    "OLLAMA_API_KEY",
    "ollama"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5-coder:7b"
)


def get_positive_integer(env_name: str, default: str) -> int:
    try:
        value = int(os.getenv(env_name, default))
    except ValueError as exc:
        raise RuntimeError(
            f"{env_name} must be an integer."
        ) from exc

    if value < 1:
        raise RuntimeError(
            f"{env_name} must be greater than zero."
        )

    return value


# --------------------------------------------------
# 2. MODEL ROUTES
# --------------------------------------------------

FRONTEND_MODEL = os.getenv(
    "FRONTEND_MODEL",
    "gemini-frontend"
).strip()

BACKEND_MODEL = os.getenv(
    "BACKEND_MODEL",
    "groq-backend"
).strip()

TESTING_MODEL = os.getenv(
    "TESTING_MODEL",
    "gemini-testing"
).strip()

PLANNER_MODEL = os.getenv(
    "PLANNER_MODEL",
    "openai-planner"
).strip()

CODEGEN_MODEL = os.getenv(
    "CODEGEN_MODEL",
    "gemini-codegen"
).strip()


# --------------------------------------------------
# 3. FALLBACK ROUTES
# --------------------------------------------------

AGENT_FALLBACK_MODEL = os.getenv(
    "AGENT_FALLBACK_MODEL",
    "ai-fallback"
).strip()

# Optional independent fallback overrides.
FRONTEND_FALLBACK_MODEL = os.getenv(
    "FRONTEND_FALLBACK_MODEL",
    AGENT_FALLBACK_MODEL
).strip()

BACKEND_FALLBACK_MODEL = os.getenv(
    "BACKEND_FALLBACK_MODEL",
    AGENT_FALLBACK_MODEL
).strip()

TESTING_FALLBACK_MODEL = os.getenv(
    "TESTING_FALLBACK_MODEL",
    AGENT_FALLBACK_MODEL
).strip()


# --------------------------------------------------
# 4. TOKEN LIMITS AND RETRIES
# --------------------------------------------------

AGENT_MAX_COMPLETION_TOKENS = get_positive_integer(
    "AGENT_MAX_COMPLETION_TOKENS",
    "15000"
)

CODEGEN_MAX_COMPLETION_TOKENS = get_positive_integer(
    "CODEGEN_MAX_COMPLETION_TOKENS",
    "8000"
)

MAX_RETRIES = get_positive_integer(
    "MAX_RETRIES",
    "2"
)


if not API_KEY:
    raise RuntimeError(
        "OMNIROUTE_API_KEY is missing from .env."
    )


# --------------------------------------------------
# 5. OMNIROUTE CLIENT
# --------------------------------------------------

client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL,
    max_retries=0,
    timeout=120.0,
)

# --------------------------------------------------
# 6. OLLAMA LOCAL CLIENT
# --------------------------------------------------

ollama_client = OpenAI(
    api_key=OLLAMA_API_KEY,
    base_url=OLLAMA_BASE_URL,
    max_retries=0,
    timeout=300.0,
)

# --------------------------------------------------
# 7. LLM ERRORS
# --------------------------------------------------

class LLMResponseError(RuntimeError):
    """Raised when an LLM response is unusable."""


# --------------------------------------------------
# 7. RETRY DELAY
# --------------------------------------------------

def get_retry_delay(error, attempt: int) -> float:
    """Determine retry delay using Retry-After when available."""

    response = getattr(error, "response", None)

    if response is not None:
        retry_after = response.headers.get("retry-after")

        if retry_after:
            try:
                return max(1.0, float(retry_after))
            except (ValueError, TypeError):
                pass

    return min(2 ** attempt, 30)


def request_with_retries(
    messages: list,
    model: str,
    max_completion_tokens: int,
):
    """Send a request through the correct provider with retries."""

    if model in ("ollama-backend", "ollama-codegen"):
        selected_client = ollama_client
        actual_model = OLLAMA_MODEL
        provider = "Ollama"
    else:
        selected_client = client
        actual_model = model
        provider = "OmniRoute"

    for attempt in range(MAX_RETRIES + 1):
        try:
            print(f"Provider: {provider}")

            return selected_client.chat.completions.create(
                model=actual_model,
                messages=messages,
                temperature=0.2,
                max_completion_tokens=max_completion_tokens,
            )

        except (
            RateLimitError,
            APIConnectionError,
            APITimeoutError,
            InternalServerError,
        ) as exc:

            if attempt >= MAX_RETRIES:
                raise LLMResponseError(
                    f"{model} failed after {MAX_RETRIES} retries: {exc}"
                ) from exc

            delay = get_retry_delay(exc, attempt)

            print(
                f"\nTemporary error from {model}: "
                f"{type(exc).__name__}"
            )
            print(f"Retrying in {delay:.1f} seconds...")
            time.sleep(delay)

        except APIStatusError as exc:
            print(f"{provider} HTTP Status: {exc.status_code}")
            print(f"{provider} Error Body: {exc.response.text}")

            raise LLMResponseError(
                f"{model} failed with HTTP {exc.status_code}."
            ) from exc

    raise LLMResponseError(
        f"{model} did not return a response."
    )


# --------------------------------------------------
# 8. CENTRALIZED LLM REQUEST
# --------------------------------------------------

def ask_llm(
    system_prompt: str,
    user_prompt: str,
    model: str,
    fallback_model: str = "",
    max_completion_tokens: int = AGENT_MAX_COMPLETION_TOKENS,
) -> str:
    """Call the selected model and use its configured fallback."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    if not fallback_model and model in (
        "ollama-backend",
        "ollama-codegen",
    ):
        fallback_model = AGENT_FALLBACK_MODEL

    models_to_try = [model]

    if fallback_model and fallback_model != model:
        models_to_try.append(fallback_model)

    for index, current_model in enumerate(models_to_try):

        print(f"\nTrying model route: {current_model}")

        try:
            response = request_with_retries(
                messages=messages,
                model=current_model,
                max_completion_tokens=max_completion_tokens,
            )

        except LLMResponseError:
            if index + 1 < len(models_to_try):
                print("Primary route failed. Switching to fallback.")
                continue
            raise

        if not response.choices:
            raise LLMResponseError(
                f"{current_model} returned no response choices."
            )

        choice = response.choices[0]
        content = choice.message.content or ""
        finish_reason = choice.finish_reason

        print(f"Finish reason: {finish_reason}")

        if response.usage:
            print("Token usage:", response.usage)

        if finish_reason == "length":
            if index + 1 < len(models_to_try):
                print(
                    f"{current_model} was truncated. "
                    f"Switching to {models_to_try[index + 1]}."
                )
                continue

            raise LLMResponseError(
                f"{current_model} reached its completion-token limit."
            )

        if finish_reason != "stop" or not content.strip():
            raise LLMResponseError(
                f"{current_model} returned an incomplete or empty response."
            )

        print(f"Successful model route: {current_model}")

        return content.strip()

    raise LLMResponseError(
        "All configured model routes failed."
    )


# --------------------------------------------------
# 9. CONFIGURATION CHECK
# --------------------------------------------------

if __name__ == "__main__":

    print("LLM Gateway: OmniRoute")
    print("Base URL:", BASE_URL)

    print("\n--- AGENT MODELS ---")
    print("Frontend:", FRONTEND_MODEL)
    print("Backend:", BACKEND_MODEL)
    print("Testing:", TESTING_MODEL)

    print("\n--- FALLBACK MODELS ---")
    print("Frontend:", FRONTEND_FALLBACK_MODEL)
    print("Backend:", BACKEND_FALLBACK_MODEL)
    print("Testing:", TESTING_FALLBACK_MODEL)

    print("\n--- OTHER MODELS ---")
    print("Planner:", PLANNER_MODEL)
    print("Code Generator:", CODEGEN_MODEL)

    print("\n--- TOKEN LIMITS ---")
    print("Agent:", AGENT_MAX_COMPLETION_TOKENS)
    print("Code Generator:", CODEGEN_MAX_COMPLETION_TOKENS)
    print("Maximum Retries:", MAX_RETRIES)
