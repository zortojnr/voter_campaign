# AI Voter Intelligence & Micro-Targeting Engine

Production-ready scaffolding for an AI-powered voter intelligence engine tailored for Nigerian political campaigns (2026–2027). It ingests voter data, analyzes sentiment and topics using Gemini, segments audiences, personalizes messaging, captures feedback via WhatsApp/SMS/email, and surfaces insights in a React dashboard.

## Tech Stack
- AI: Google Gemini 1.5 Pro
- Backend: FastAPI (Python)
- Frontend: React + Tailwind (Vite)
- Database: Supabase (PostgreSQL) or local SQLite for dev fallback
- Messaging: WhatsApp Business API, Termii, Twilio
- Automation: n8n sample workflow
- Hosting: Render (backend), Vercel (frontend)

## Structure
```
root/
  backend/
    main.py
    db.py
    models.sql
    ai_analysis.py
    messaging.py
    templates/persuade_msg.j2
    requirements.txt
    README.md

  frontend/
    package.json
    tailwind.config.js
    postcss.config.js
    vite.config.js
    index.html
    src/
      index.jsx
      index.css
      App.jsx
      services/api.js
      pages/Dashboard.jsx
      pages/Segments.jsx
      pages/Messages.jsx
      components/Navbar.jsx

  n8n/voter_engine_workflow.json
  scripts/cluster_voters.py
  scripts/enrich_data.py
  .env.example
  README.md
```

## Quickstart

1. Copy `.env.example` to `.env` and fill values.
2. Backend:
   - `python -m venv .venv && .venv/Scripts/activate`
   - `pip install -r backend/requirements.txt`
   - `uvicorn backend.main:app --reload --port 8000`
3. Frontend:
   - `cd frontend`
   - `npm install`
   - `npm run dev`
4. Visit the frontend dev server URL and connect to backend via `VITE_API_URL`.

## Notes
- If `DATABASE_URL` is not set, backend uses an SQLite file `local.db` for development.
- Gemini features require `GEMINI_API_KEY`.
- Messaging providers require their respective API credentials.
- Supabase Realtime on the frontend is optional; if configured, the dashboard will live-update.