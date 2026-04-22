import anthropic
from config.settings import settings

def get_client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

def generate_message(prompt: str) -> str:
    client = get_client()
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text
