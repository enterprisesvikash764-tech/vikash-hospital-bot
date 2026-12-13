from fastapi import FastAPI, Request, Query
from fastapi.responses import PlainTextResponse
import requests
from faq_data import CATEGORIES

app = FastAPI()

VERIFY_TOKEN = "vikash_hospital_123"
WHATSAPP_TOKEN = "EAAep6WxpEdMBTGbQ3QEkdoZAmePxzq8GOZApRspFAVIUv8dlNotLsz2KZABNl4mg73ogTX7IobeGns7uusN6S8BwbHEyxQqtSYbSfn3DZBMu1M8ySvxeU1FvVhZCBXLoSg7B9FZBUwqOsNS3h03ZByI1RJQrWWroZAUv27qXVlTi8o8dGBOyws3leoA0a0ReWGUF6Ae7ZAPnQttfpycfmKsJjScZCtZAmZCPNWcuch9wW2i5x0aMjjL0nZBBAkC9JaxT7kK2aCDjW2YxbCEneW8qhwPx2zZA1a"
PHONE_NUMBER_ID = "1555744104278496"

@app.get("/")
def home():
    return {"status": "Vikash Hospital Clickable 50 Q&A Menu is Live!"}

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
        entries = data.get("entry") or list()
        if len(entries) > 0:
            changes = entries[0].get("changes") or list()
            if len(changes) > 0:
                value = changes[0].get("value") or dict()
                messages = value.get("messages") or list()
                if len(messages) > 0:
                    msg = messages[0]
                    sender = msg.get("from")
                    msg_type = msg.get("type")

                    if msg_type == "interactive":
                        inter = msg.get("interactive") or dict()
                        inter_type = inter.get("type")
                        if inter_type == "list_reply":
                            selected_id = (inter.get("list_reply") or dict()).get("id", "")
                            if selected_id.startswith("cat_"):
                                send_questions_list(sender, selected_id)
                            elif selected_id.startswith("q"):
                                send_exact_answer(sender, selected_id)
                        elif inter_type == "button_reply":
                            btn_id = (inter.get("button_reply") or dict()).get("id", "")
                            if btn_id == "btn_menu":
                                send_main_categories(sender)
                            elif btn_id == "btn_appt":
                                send_text_with_menu_btn(sender, "📅 *Book Appointment:*\nAppointment book karne ke liye kripya hamare reception helpline *+91-8278906409* par call karein ya apna *Naam, Umar aur Doctor ka naam* yahan bhejein.")
                    elif msg_type == "text":
                        send_main_categories(sender)
    except Exception as e:
        print("Error:", e)
    return {"status": "ok"}

def send_whatsapp_api(payload):
    host = "graph" + "." + "facebook" + "." + "com"
    api_url = f"https://{host}/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    res = requests.post(api_url, json=payload, headers=headers)
    print("API Response:", res.status_code, res.text)

def send_main_categories(to_number):
    rows = list()
    for cat_id, cat_data in CATEGORIES.items():
        rows.append({
            "id": cat_id,
            "title": cat_data["title"][:24],
            "description": cat_data["desc"][:72]
        })
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "header": {"type": "text", "text": "Vikash Hospital Helpdesk"},
            "body": {"text": "Namaste! *Vikash Hospital* mein aapka swagat hai. Jaankari ke liye neeche *View Options* par click karke apni category chunein:"},
            "footer": {"text": "50 Sawal-Jawab | 24x7 Enquiry"},
            "action": {
                "button": "View Options",
                "sections": [{"title": "Hospital Categories", "rows": rows}]
            }
        }
    }
    send_whatsapp_api(payload)

def send_questions_list(to_number, cat_id):
    cat = CATEGORIES.get(cat_id)
    if not cat:
        return send_main_categories(to_number)
    rows = list()
    for q in cat["questions"]:
        rows.append({
            "id": q["id"],
            "title": q["short"][:24],
            "description": q["full_q"][:72]
        })
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "header": {"type": "text", "text": cat["title"][:60]},
            "body": {"text": "Kripya neeche *Select Question* par click karke apna sawal chunein:"},
            "action": {
                "button": "Select Question",
                "sections": [{"title": "Sawal Chunein", "rows": rows}]
            }
        }
    }
    send_whatsapp_api(payload)

def send_exact_answer(to_number, q_id):
    for cat in CATEGORIES.values():
        for q in cat["questions"]:
            if q["id"] == q_id:
                reply_text = f"❓ *{q['full_q']}*\n\n✅ *Jawab:* {q['a']}"
                return send_text_with_menu_btn(to_number, reply_text)
    send_main_categories(to_number)

def send_text_with_menu_btn(to_number, text_body):
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": text_body},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "btn_menu", "title": "Main Menu"}},
                    {"type": "reply", "reply": {"id": "btn_appt", "title": "Book Appointment"}}
                ]
            }
        }
    }
    send_whatsapp_api(payload)
