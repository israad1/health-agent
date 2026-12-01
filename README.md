# HealthAgent

> The AI that remembers your patients so you don't have to.

A production-grade healthcare voice AI that handles inbound patient calls via Twilio, persists memory across every interaction, schedules specialty appointments, and integrates with healthcare backend systems.

Built for real clinic workflows: inbound calls, long-term patient memory, specialty scheduling, and insurance checks — end to end.

---

## Architecture

```
Patient Call (Phone)
        │
   [Twilio Voice]
        │
   [FastAPI Backend / Python] ────── [Claude claude-sonnet-4-6]
        │                                      │
   [Session Manager]               [Prompt Builder (context-aware)]
        │
   ┌────┴────────────────────┐
   │                         │
[Supabase PostgreSQL]    [Mock EHR Service]
(patient memory,          (FHIR-lite: appointments,
 interaction history,      providers, slots,
 preferences)              insurance verification)
        │
   [Next.js Dashboard]
   (live call monitor · patient explorer · analytics · config)
```

## Features

| Feature | What it demonstrates |
|---|---|
| Voice AI via Twilio | Telephony integration, real phone calls |
| Patient memory | Persistent context across every interaction |
| Mock EHR (FHIR-lite) | Healthcare systems integration |
| Insurance verification | Multi-system API integration |
| Specialty routing | Clinical protocol intelligence |
| Operations dashboard | FDE mindset: build it AND monitor it |
| SSE live transcript | Real-time full-stack engineering |

## Stack

- **Backend:** Python 3.12 / FastAPI / async
- **Voice:** Twilio Voice + Media Streams
- **AI:** Claude claude-sonnet-4-6 (Anthropic) with tool calling
- **Database:** Supabase (PostgreSQL)
- **EHR:** Custom FHIR-lite FastAPI service
- **Dashboard:** Next.js 16 / Tailwind / Recharts
- **Deploy:** Railway (backend) + Vercel (dashboard)

---

## Quick Start

### 1. Clone and configure

```bash
git clone <repo>
cp .env.example .env
# Fill in ANTHROPIC_API_KEY, TWILIO_*, SUPABASE_*
```

### 2. Run database migration

Open your Supabase project → SQL Editor → paste `backend/db/migrate.sql` → Run.

### 3. Start services (local)

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000

# Mock EHR (separate terminal)
uvicorn mock_ehr.main:app --reload --port 8001

# Dashboard (separate terminal)
cd dashboard
npm install
npm run dev
```

Or with Docker:
```bash
docker-compose up
```

### 4. Test the conversation engine

```bash
python -m backend.test_conversation
```

### 5. Set up Twilio

1. Buy a Twilio phone number
2. Set the Voice webhook URL to `https://your-railway-url.com/voice/incoming`
3. Call the number — HealthAgent picks up

---

## Project Structure

```
healthagent/
├── backend/               # Python FastAPI
│   ├── main.py            # App entrypoint
│   ├── agent/             # Claude conversation engine + memory
│   ├── integrations/      # Twilio, EHR client, insurance
│   ├── routers/           # Voice, patients, appointments, analytics
│   └── db/                # Supabase models + queries
├── mock_ehr/              # Standalone FHIR-lite EHR service
├── dashboard/             # Next.js operations dashboard
│   └── app/
│       ├── page.tsx       # Live call monitor (SSE)
│       ├── patients/      # Patient memory explorer
│       ├── analytics/     # Call volume, conversion, specialties
│       └── config/        # Agent prompt + specialty config
├── plan_T.md              # Full project spec
└── docker-compose.yml
```

---

## Deployment

### Backend → Railway

```bash
railway login
railway init
railway up
# Set all env vars in Railway dashboard
```

### Dashboard → Vercel

```bash
cd dashboard
vercel --prod
# Set NEXT_PUBLIC_API_URL to your Railway backend URL
```

---

## How it works

1. Patient calls the Twilio number
2. `/voice/incoming` fires — backend looks up patient by caller ID
3. If known patient: builds context-aware prompt with name, history, preferences, open appointments
4. Agent greets patient by name, references their last call
5. Patient speaks → `/voice/respond` sends speech to Claude
6. Claude calls tools (get slots, book appointment, verify insurance) as needed
7. Response returned as TwiML speech back to patient
8. Post-call: transcript + intent + outcome saved to Supabase
9. Dashboard shows live transcript via SSE, analytics update automatically

---

## Key Design Decisions

- **Session state in memory** — call sessions live in process memory (use Redis in production at scale)
- **FHIR-lite patterns** — EHR service uses FHIR-inspired resource naming (providers, slots, appointments)
- **Tool calling for actions** — agent never hallucinates booking; always uses `schedule_appointment` tool
- **Dynamic system prompt** — every call gets a fresh prompt injected with real patient context
- **SSE for live updates** — chosen over WebSockets for simplicity; scales fine for ops dashboard use case
