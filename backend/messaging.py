import os
import requests
from dotenv import load_dotenv
from typing import Optional

from .db import message_logs, get_session


load_dotenv()

TERMII_API_KEY = os.getenv("TERMII_API_KEY")
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_PHONE = os.getenv("TWILIO_PHONE")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")


def log_message(direction: str, channel: str, to_phone: str, from_phone: str, content: str, status: str, provider_msg_id: Optional[str] = None):
    session = get_session()
    ins = message_logs.insert().values(
        direction=direction,
        channel=channel,
        to_phone=to_phone,
        from_phone=from_phone,
        content=content,
        status=status,
        provider_msg_id=provider_msg_id,
    )
    session.execute(ins)
    session.commit()
    session.close()


def send_whatsapp(phone: str, message: str) -> bool:
    """Send WhatsApp message via WhatsApp Business Cloud API (placeholder)."""
    if not WHATSAPP_TOKEN:
        # Dev fallback: log only
        log_message("outbound", "whatsapp", phone, "", message, "mock_sent")
        return True

    # Replace with actual WhatsApp Business API endpoint details
    # Example structure; user must configure their phone number ID and endpoint
    try:
        resp = requests.post(
            "https://graph.facebook.com/v17.0/YOUR_PHONE_NUMBER_ID/messages",
            headers={"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"},
            json={
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "text",
                "text": {"body": message},
            },
            timeout=10,
        )
        status = "sent" if resp.status_code in (200, 201) else f"error_{resp.status_code}"
        provider_id = resp.json().get("messages", [{}])[0].get("id") if resp.ok else None
        log_message("outbound", "whatsapp", phone, "", message, status, provider_id)
        return resp.ok
    except Exception:
        log_message("outbound", "whatsapp", phone, "", message, "error_exception")
        return False


def send_termii_sms(phone: str, message: str) -> bool:
    if not TERMII_API_KEY:
        log_message("outbound", "sms", phone, "", message, "mock_sent")
        return True
    # Minimal Termii example; replace channel/sender_id
    try:
        resp = requests.post(
            "https://api.termii.com/api/sms/send",
            json={
                "api_key": TERMII_API_KEY,
                "to": phone,
                "from": "Termii",
                "sms": message,
                "type": "plain",
                "channel": "generic",
            },
            timeout=10,
        )
        status = "sent" if resp.status_code in (200, 201) else f"error_{resp.status_code}"
        log_message("outbound", "sms", phone, "", message, status)
        return resp.ok
    except Exception:
        log_message("outbound", "sms", phone, "", message, "error_exception")
        return False


def send_twilio_sms(phone: str, message: str) -> bool:
    if not (TWILIO_SID and TWILIO_TOKEN and TWILIO_PHONE):
        log_message("outbound", "sms", phone, TWILIO_PHONE or "", message, "mock_sent")
        return True
    try:
        from requests.auth import HTTPBasicAuth
        resp = requests.post(
            f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_SID}/Messages.json",
            data={"To": phone, "From": TWILIO_PHONE, "Body": message},
            auth=HTTPBasicAuth(TWILIO_SID, TWILIO_TOKEN),
            timeout=10,
        )
        status = "sent" if resp.status_code in (200, 201) else f"error_{resp.status_code}"
        provider_id = resp.json().get("sid") if resp.ok else None
        log_message("outbound", "sms", phone, TWILIO_PHONE, message, status, provider_id)
        return resp.ok
    except Exception:
        log_message("outbound", "sms", phone, TWILIO_PHONE or "", message, "error_exception")
        return False