
from llm_client import ask_llm

if __name__ == "__main__":
    response = ask_llm(
        system_prompt="You are a helpful AI assistant.",
        user_prompt="Explain Python dictionaries in 3 points.",
        model="groq_dev",
        max_completion_tokens=2000,
    )

    print("\nLLM RESPONSE:")
    print(response)
