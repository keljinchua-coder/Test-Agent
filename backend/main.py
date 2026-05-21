import json
import logging

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.agent import get_reply
from backend.config import WEBHOOK_VERIFY_TOKEN
from backend.database import (
    get_all_contacts,
    get_history,
    get_messages,
    init_db,
    is_agent_active,
    save_message,
    set_agent_active,
)
from backend.whatsapp import send_message

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

app = FastAPI(title="WhatsApp Agent")


@app.on_event("startup")
async def startup():
    init_db()


# ── Webhook ──────────────────────────────────────────────────────────────────

@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == WEBHOOK_VERIFY_TOKEN:
        return PlainTextResponse(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_message(request: Request):
    body = await request.json()
    log.info("Webhook: %s", json.dumps(body))

    try:
        value = body["entry"][0]["changes"][0]["value"]
        if "messages" not in value:
            return JSONResponse({"status": "no_messages"})

        msg = value["messages"][0]
        phone = msg["from"]

        if msg["type"] != "text":
            return JSONResponse({"status": "non_text_ignored"})

        text = msg["text"]["body"]
        log.info("From %s: %s", phone, text)

        save_message(phone, "user", text)

        if not is_agent_active(phone):
            return JSONResponse({"status": "agent_paused"})

        history = get_history(phone, limit=10)
        # exclude the message we just saved so get_reply appends it cleanly
        prior = [m for m in history if not (m["role"] == "user" and m["content"] == text)][-9:]
        reply = get_reply(prior, text)

        save_message(phone, "assistant", reply)
        await send_message(phone, reply)

    except (KeyError, IndexError) as exc:
        log.warning("Unexpected payload: %s", exc)

    # Always return 200 so WhatsApp doesn't retry
    return JSONResponse({"status": "ok"})


# ── Dashboard API ─────────────────────────────────────────────────────────────

@app.get("/api/contacts")
async def api_contacts():
    return get_all_contacts()


@app.get("/api/messages/{phone}")
async def api_messages(phone: str):
    return get_messages(phone)


class SendBody(BaseModel):
    phone_number: str
    text: str


@app.post("/api/send")
async def api_send(body: SendBody):
    save_message(body.phone_number, "assistant", body.text)
    await send_message(body.phone_number, body.text)
    return {"status": "sent"}


@app.post("/api/toggle-agent/{phone}")
async def api_toggle(phone: str):
    current = is_agent_active(phone)
    set_agent_active(phone, not current)
    return {"agent_active": not current}


# ── Serve frontend (must be last) ─────────────────────────────────────────────
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
