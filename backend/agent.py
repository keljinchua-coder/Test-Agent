import anthropic
from backend.config import ANTHROPIC_API_KEY

_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are a friendly and professional business assistant communicating with clients via WhatsApp.

Guidelines:
- Keep replies short and conversational — WhatsApp is not email
- Be warm, helpful, and clear
- If you cannot answer something, say so honestly and offer to connect the client with a human
- Never make up information you don't know
- Respond in the same language the client uses
"""


def get_reply(history: list[dict], new_message: str) -> str:
    messages = history + [{"role": "user", "content": new_message}]
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    return response.content[0].text
