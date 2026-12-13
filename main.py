from fastapi import FastAPI, Request, Query
from fastapi.responses import PlainTextResponse
import requests
import difflib
from faq_data import FAQ_LIST

app = FastAPI()

VERIFY_TOKEN = "vikash_hospital_123"
WHATSAPP_TOKEN = "EAAep6WxpEdMBTGzNmix7CNIQvV5IpQ56IeopUrypvy1OjrZAXVOCdC9xcxU199VkBlyT1jsgo51mBMHjJAdhn1ZAfIPRrquxFoIM9cpZAZBFDNoLcytduOVJVgoxEWED0IH7o4B4mSQPXlCZAOHEQZCZCJLIVpPpfdxbhsx0uVZCZCDXgUuINvegijIEjYWffMLg62Pv37qqX9TSOkw1l4B7UGTQ23oCZB5YjwQL5ZBtYZBbLRb5PzItTfz4cDee4yGv7bQhZAAyHKMwXu9ZBiBksFVzaLK3zzCwZDZD"
PHONE_NUMBER_ID = "1555744104278496"

@app.get("/")
def home():
    return {"status": "Vikash Hospital Bot with 50 FAQs is Live!"}

@app.get("/webhook")
def verify_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(content=challenge, status_code=200)
    return PlainTextResponse(content="Verification failed", status_code=403)

def find_best_answer(user_text: str) -> str:
    query = user_text.lower().strip()
    best_score = 0.0
    best_answer = None
    query_words = set(query.split())

    for item in FAQ_LIST:
        q_words = set(item["q"].split())
        common = len(query_words.intersection(q_words))
        word_score = common / max(len(query_words), 1)
        seq_score = difflib.SequenceMatcher(None, query, item["q"]).ratio()
        total_score = (word_score * 0.7) + (seq_score * 0.3)
        if total_score > best_score:
            best_score = total_score
            best_answer = item["a"]

    if best_score >= 0.25 and best_answer:
        return best_answer
    return "Maaf kijiye, mujhe is sawal ka exact jawab nahi mila. Kripya apna sawal thoda aur spasht likhein ya neeche diye gaye buttons ka upyog karein."

@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()
    try:
        entries = data.get("entry", [])
        if entries:
            changes = entries[0].get("changes", [])
            if changes:
                value = changes[0].get("value", {})
                messages = value.get("messages", [])
                if messages:
                    msg = messages[0]
                    sender = msg.get("from")
                    msg_type = msg.get("type")

                    if msg_type == "interactive":
                        btn_id = msg.get("interactive", {}).get("button_reply", {}).get("id")
                        if btn_id == "btn_opd":
                            send_text(sender, "🕒 *OPD Timings:*\nSubah: 9:00 AM - 2:00 PM\nShaam: 5:00 PM - 8:00 PM\n(Emergency 24x7 khuli rehti hai)")
                        elif btn_id == "btn_appt":
                            send_text(sender, "📅 *Book Appointment:*\nAppointment book karne ke liye kripya apna *Naam, Umar, aur Doctor/Department* likh kar bhejein. Hamari team turant slot confirm karegi.")
                        elif btn_id == "btn_loc":
                            send_text(sender, "📍 *Vikash Hospital Location:*\nMain Road, Near City Center.\nHelpdesk: +91-8278906409")
                    elif msg_type == "text":
                        text = msg.get("text", {}).get("body", "").strip().lower()
                        if text in ["hi", "hello", "namaste", "hlo", "menu", "start"]:
                            send_welcome_buttons(sender)
                        else:
                            reply = find_best_answer(text)
                            send_text(sender, reply)
    except Exception as e:
        print("Error:", e)
    return {"status": "ok"}

def send_text(to_number, text_body):
    host = "graph" + "." + "facebook" + "." + "com"
    api_url = f"https://{host}/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {"messaging_product": "whatsapp", "to": to_number, "type": "text", "text": {"body": text_body}}
    res = requests.post(api_url, json=payload, headers=headers)
    print("Text Sent:", res.status_code, res.text)

def send_welcome_buttons(to_number):
    host = "graph" + "." + "facebook" + "." + "com"
    api_url = f"https://{host}/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": "Namaste! *Vikash Hospital* mein aapka swagat hai. Kripya option chunein ya apna koi bhi sawal type karein:"},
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
    print("Buttons Sent:", res.status_code, res.text)
