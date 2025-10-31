import os
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import (
    create_engine, MetaData, Table, Column, Integer, String, Text,
    DateTime, Float, ForeignKey, JSON
)
from sqlalchemy.orm import sessionmaker


load_dotenv()

DATABASE_URL = (
    os.getenv("DATABASE_URL")
    or os.getenv("SUPABASE_DB_URL")
    or "sqlite:///local.db"
)

# Engine & session
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

metadata = MetaData()

# Tables
voters = Table(
    "voters",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("external_id", String(128)),
    Column("name", String(256)),
    Column("phone", String(64), index=True),
    Column("email", String(256)),
    Column("state", String(128)),
    Column("lga", String(128)),
    Column("ward", String(128)),
    Column("language", String(64)),
    Column("topics_json", JSON),
    Column("created_at", DateTime, default=datetime.utcnow, index=True),
)

voter_signals = Table(
    "voter_signals",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("voter_id", Integer, ForeignKey("voters.id", ondelete="CASCADE"), index=True),
    Column("topics", JSON),
    Column("sentiment", Float),
    Column("persuasion_score", Integer),
    Column("segment_label", String(128)),
    Column("updated_at", DateTime, default=datetime.utcnow, onupdate=datetime.utcnow),
)

message_logs = Table(
    "message_logs",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("voter_id", Integer, ForeignKey("voters.id", ondelete="SET NULL"), nullable=True),
    Column("direction", String(16)),  # inbound/outbound
    Column("channel", String(32)),    # whatsapp/sms/email
    Column("to_phone", String(64)),
    Column("from_phone", String(64)),
    Column("content", Text),
    Column("status", String(64)),
    Column("provider_msg_id", String(128)),
    Column("created_at", DateTime, default=datetime.utcnow, index=True),
)

segments = Table(
    "segments",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("label", String(128), unique=True),
    Column("description", Text),
    Column("centroid_json", JSON),
    Column("size", Integer, default=0),
    Column("created_at", DateTime, default=datetime.utcnow),
)


def init_db():
    metadata.create_all(engine)


def get_session():
    return SessionLocal()