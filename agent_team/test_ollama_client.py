from llm_client import ask_llm

response = ask_llm(
    system_prompt="You are a helpful Python assistant.",
    user_prompt="Explain FastAPI in exactly three simple points.",
    model="ollama-backend",
    max_completion_tokens=500,
)

print("\n=== OLLAMA RESPONSE ===")
print(response)