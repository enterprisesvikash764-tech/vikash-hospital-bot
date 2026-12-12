from fastapi import FastAPI, Request, Query
from fastapi.responses import PlainTextResponse
import requests

app = FastAPI()

VERIFY_TOKEN = "vikash_hospital_123"
WHATSAPP_TOKEN = "EAAep6WxpEdMBTNUclcCnW5ZB33bA55WHfL4WepYrEsdXZATGmAIsyPvAoqQhpoQD6ZBYEiYP5hDJvHd9P9LmbREDGN47hkUMhObcPXuMoFMyho3BZA3XBt7eZACAwnqDZBbJt109yK5nxdYFxyUoHnvNaKLEm5W9Q8ACzxvKSDuJk1zupyZB8TWR7RjdOcI7ZBR3zlD6gdIGwHo51htP5eazQ603RswVqDoroXQYkCIIIAHWJ08yNvrrCZABJkMCVRApSFUlM1ttZCd4JXN7FB7nhOndIw"
PHONE_NUMBER_ID = "1555744104278496"

@app.get("/")
def home():
    return {"status": "Vikash Hospital Bot is Live!"}

@app.get("/webhook")
def verify_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(content=challenge, status_code=200)
    return PlainTextResponse(content="Verification failed", status_code=403)

@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" in entry:
            msg = entry["messages"][0]
            sender = msg["from"]
            send_welcome_buttons(sender)
    except Exception as e:
        print("Error:", e)
    return {"status": "ok"}

def send_welcome_buttons(to_number):
    host = "graph" + "." + "facebook" + "." + "com"
    api_url = f"https://{host}/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": "Namaste! *Vikash Hospital* mein aapka swagat hai. Kripya neeche diye gaye options chunein:"
            },
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "btn_opd", "title": "OPD Timings"}},
                    {"type": "reply", "reply": {"id": "btn_appt", "title": "Book Appointment"}},
                    {"type": "reply", "reply": {"id": "btn_loc", "title": "Hospital Location"}}
                ]
            }
        }
    }
    res = requests.post(api_url, json=payload, headers=headers)
    print("Meta Response:", res.status_code, res.text)

