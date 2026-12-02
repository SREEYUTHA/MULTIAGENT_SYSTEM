
from llm_client import ask_llm, BACKEND_MODEL

reply = ask_llm(
    system_prompt="You are a helpful Python assistant.",
    user_prompt="Reply with exactly: LLM connection successful.",
    model=BACKEND_MODEL,
)

print(f"{BACKEND_MODEL} response:", reply)
