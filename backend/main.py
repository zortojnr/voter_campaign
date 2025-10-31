import os
import io
import csv
from typing import List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from .db import init_db, get_session, voters, voter_signals, message_logs
from .ai_analysis import analyze_text, compute_persuasion_score
from .messaging import send_whatsapp, send_termii_sms, send_twilio_sms


load_dotenv()

app = FastAPI(title="AI Voter Intelligence & Micro-Targeting Engine")

origins = [
    os.getenv("CORS_ORIGIN", "http://localhost:5173"),
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ingest/csv")
async def ingest_csv(file: UploadFile = File(...)):
    content = await file.read()
    text_stream = io.StringIO(content.decode("utf-8", errors="ignore"))
    reader = csv.DictReader(text_stream)
    expected = ["external_id", "name", "phone", "email", "state", "lga", "ward", "language", "topics_json"]

    session = get_session()
    inserted = 0
    for row in reader:
        data = {k: row.get(k) for k in expected}
        # Normalize types
        phone = data.get("phone")
        data["phone"] = str(phone) if phone else None
        # topics_json may be a JSON string; try to parse
        tj = data.get("topics_json")
        if tj:
            try:
                import json
                data["topics_json"] = json.loads(tj)
            except Exception:
                data["topics_json"] = None
        ins = voters.insert().values(**data)
        session.execute(ins)
        inserted += 1
    session.commit()
    session.close()
    return {"inserted": inserted}


class WhatsAppMessage(BaseModel):
    from_phone: str
    to_phone: str
    content: str
    voter_external_id: str | None = None


@app.post("/webhook/whatsapp")
async def whatsapp_webhook(payload: WhatsAppMessage):
    session = get_session()
    # Log inbound
    session.execute(
        message_logs.insert().values(
            direction="inbound",
            channel="whatsapp",
            to_phone=payload.to_phone,
            from_phone=payload.from_phone,
            content=payload.content,
            status="received",
        )
    )
    # Find voter by phone
    voter = session.execute(voters.select().where(voters.c.phone == payload.from_phone)).fetchone()
    voter_id = voter[0] if voter else None

    # Analyze reply
    analysis = analyze_text(payload.content)
    sentiment = float(analysis.get("sentiment", 0.0))
    persuasion = compute_persuasion_score(sentiment, analysis.get("interest_label", "undecided"))

    if voter_id:
        upsert = voter_signals.insert().values(
            voter_id=voter_id,
            topics=analysis.get("topics"),
            sentiment=sentiment,
            persuasion_score=persuasion,
            segment_label=analysis.get("interest_label"),
        )
        session.execute(upsert)
        session.commit()
    session.close()
    return {"ok": True, "analysis": analysis, "persuasion_score": persuasion}


@app.get("/signals/summary")
def signals_summary():
    session = get_session()
    # Aggregate sentiment & persuasion
    rows = session.execute(voter_signals.select()).fetchall()
    count = len(rows)
    avg_sentiment = sum(r[3] or 0 for r in rows) / count if count else 0
    avg_persuasion = sum(r[4] or 0 for r in rows) / count if count else 0
    # Segment counts
    seg_counts: Dict[str, int] = {}
    for r in rows:
        label = r[5] or "unknown"
        seg_counts[label] = seg_counts.get(label, 0) + 1
    session.close()
    return {
        "total_signals": count,
        "avg_sentiment": avg_sentiment,
        "avg_persuasion": avg_persuasion,
        "segments": seg_counts,
    }


@app.get("/messages/history")
def messages_history(limit: int = 50):
    session = get_session()
    rows = session.execute(
        message_logs.select().order_by(message_logs.c.created_at.desc()).limit(limit)
    ).fetchall()
    session.close()
    history = [
        {
            "direction": r[2],
            "channel": r[3],
            "to_phone": r[4],
            "from_phone": r[5],
            "content": r[6],
            "status": r[7],
            "created_at": str(r[9]),
        }
        for r in rows
    ]
    return {"messages": history}


class SendMessageBody(BaseModel):
    channel: str # whatsapp|sms_termii|sms_twilio
    phone: str
    message: str


@app.post("/send")
def send_message(body: SendMessageBody):
    ok = False
    if body.channel == "whatsapp":
        ok = send_whatsapp(body.phone, body.message)
    elif body.channel == "sms_termii":
        ok = send_termii_sms(body.phone, body.message)
    elif body.channel == "sms_twilio":
        ok = send_twilio_sms(body.phone, body.message)
    else:
        return {"ok": False, "error": "unknown_channel"}
    return {"ok": ok}