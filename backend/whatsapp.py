import httpx
from backend.config import WHATSAPP_TOKEN, PHONE_NUMBER_ID

_API_URL = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"


async def send_message(to: str, text: str) -> dict:
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(_API_URL, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        return resp.json()
