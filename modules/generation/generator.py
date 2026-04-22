from core.llm import generate_message

def call_llm(prompt: str) -> str:
    return generate_message(prompt)
