import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

ALLOWED_ORIGINS = [
    "https://aleksviphoto.ru",
    "https://www.aleksviphoto.ru",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["Content-Type"],
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")


class OrderPayload(BaseModel):
    name: str
    contact: str
    date: str = ""
    details: str


@app.get("/")
@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/api/order")
async def send_order(order: OrderPayload):
    if not BOT_TOKEN or not CHAT_ID:
        raise HTTPException(status_code=500, detail="Server credentials not configured")

    message_lines = [
        "📸 *Новая заявка с калькулятора (aleksviphoto.ru)*",
        "",
        f"👤 *Имя:* {order.name}",
        f"📞 *Контакт:* {order.contact}",
        f"📅 *Желаемая дата:* {order.date or 'Не указана'}",
        "",
        order.details,
    ]
    text = "\n".join(message_lines)

    tg_url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(tg_url, json=payload)

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to send Telegram message")

    return {"ok": True}
