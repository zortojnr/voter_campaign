# Backend (FastAPI)

Implements ingestion endpoints, WhatsApp webhook processing, AI analysis via Gemini, segmentation, and messaging integrations.

## Run

1. Create and activate virtualenv:
   - Windows PowerShell: `python -m venv .venv; . .venv/Scripts/Activate.ps1`
2. Install dependencies: `pip install -r requirements.txt`
3. Set environment variables (see `.env.example`).
4. Start dev server: `uvicorn backend.main:app --reload --port 8000`

## Endpoints
- `POST /ingest/csv`: Upload CSV of voters.
- `POST /webhook/whatsapp`: Receive WhatsApp replies.
- `GET /signals/summary`: Dashboard summary.
- `GET /messages/history`: Recent messages.

## Database
- Uses `DATABASE_URL` for Supabase Postgres. Falls back to `sqlite:///local.db` if missing.
- Tables: `voters`, `voter_signals`, `message_logs`, `segments`.