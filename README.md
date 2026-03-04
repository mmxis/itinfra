# Prism — Agent-Powered Competitor Intelligence Platform

Prism transforms your social media agency from selling info products into delivering automated, AI-powered competitor intelligence as a mini SaaS for each client.

## What It Does

Every week, Prism automatically:

1. **Scrapes** your clients' competitors on Instagram & LinkedIn
2. **Analyzes** patterns, engagement trends, and content gaps using Claude AI
3. **Generates** a concrete content strategy with scroll-stopping post ideas
4. **Delivers** a polished executive report to Google Docs
5. **Tracks** everything in a branded client dashboard

Each client gets their own isolated tenant with their own competitors, reports, and content calendar.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Client Dashboard                       │
│                  (Next.js + Tailwind)                    │
├─────────────────────────────────────────────────────────┤
│                    FastAPI Backend                        │
│            Auth │ REST API │ Scheduler                   │
├────────┬────────┬──────────┬────────────────────────────┤
│Scraper │Analyst │Strategist│Reporter    (Claude AI)      │
│ Agent  │ Agent  │  Agent   │ Agent                       │
├────────┴────────┴──────────┴────────────────────────────┤
│  Google Workspace  │  HubSpot CRM  │  Miro Boards       │
└────────────────────┴───────────────┴────────────────────┘
```

### Agent Pipeline

| Agent | Role | Output |
|-------|------|--------|
| **Scraper** | Collects competitor social data | Raw metrics & posts |
| **Analyst** | Finds patterns, gaps, threats | Competitive analysis JSON |
| **Strategist** | Creates content plan | 14-day content calendar |
| **Reporter** | Compiles executive report | Client-ready brief |
| **Orchestrator** | Runs the full pipeline | End-to-end automation |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- An Anthropic API key (for Claude)
- Optional: Google Workspace, HubSpot, Miro credentials

### 1. Clone & Configure

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 2. Launch

```bash
docker compose up -d
```

### 3. Setup Admin

```bash
docker compose exec backend python /app/../scripts/setup_admin.py
```

### 4. Seed Demo Data (Optional)

```bash
docker compose exec backend python /app/../scripts/seed_demo.py
```

### 5. Open Dashboard

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Admin login: `admin@prism.local` / `changeme123`

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/auth/login` | Authenticate |
| `POST` | `/api/v1/auth/register` | Register user |
| `GET` | `/api/v1/dashboard/overview` | Dashboard stats |
| `GET` | `/api/v1/dashboard/competitor-trends` | Follower trends |
| `GET/POST` | `/api/v1/competitors` | List/add competitors |
| `POST` | `/api/v1/intelligence/run` | Trigger full pipeline |
| `GET` | `/api/v1/intelligence/reports` | List reports |
| `GET` | `/api/v1/intelligence/suggestions` | Content suggestions |
| `GET/POST` | `/api/v1/tenants` | Manage client orgs (admin) |

## Integrations

### Google Workspace
- **Docs**: Auto-generates formatted intelligence reports
- **Sheets**: Exports competitor metrics for tracking over time
- **Drive**: Stores all deliverables in organized folders

Setup: Create a Google Cloud service account, download the JSON key, and set `GOOGLE_CREDENTIALS_JSON` in `.env`.

### HubSpot
- Syncs client tenants as CRM contacts
- Logs report deliveries as notes on contacts
- Creates upsell deals when AI spots opportunities

Setup: Generate a private app access token in HubSpot and set `HUBSPOT_ACCESS_TOKEN`.

### Miro
- Auto-creates competitive landscape boards with sticky notes
- Visualizes opportunities, threats, and competitor positioning

Setup: Create a Miro app and set `MIRO_ACCESS_TOKEN`.

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agents/            # AI agent team
│   │   │   ├── base.py        # Base agent with Claude integration
│   │   │   ├── scraper.py     # Competitor data collection
│   │   │   ├── analyst.py     # Pattern analysis & gap detection
│   │   │   ├── strategist.py  # Content strategy generation
│   │   │   ├── reporter.py    # Report compilation
│   │   │   └── orchestrator.py# Pipeline coordination
│   │   ├── api/routes/        # REST API endpoints
│   │   ├── integrations/      # Google, HubSpot, Miro
│   │   ├── models/            # Database models
│   │   ├── services/          # Auth, scheduling
│   │   ├── config.py          # Settings
│   │   └── main.py            # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/               # Next.js pages
│   │   ├── components/        # React components
│   │   └── lib/api.ts         # API client
│   ├── Dockerfile
│   └── package.json
├── scripts/                   # Setup & seed scripts
├── docker-compose.yml         # Full stack deployment
├── .env.example               # Configuration template
└── README.md
```

## Monetization: How to Sell This

| Tier | Price | Includes |
|------|-------|----------|
| **Starter** | $497/mo | 3 competitors, weekly reports, dashboard |
| **Growth** | $997/mo | 10 competitors, daily scans, content calendar, Google Docs |
| **Enterprise** | $2,497/mo | Unlimited competitors, HubSpot sync, Miro boards, 1:1 strategy calls |

### Value Proposition for Clients

> "Every Monday morning, you wake up to a complete competitor intelligence brief in your Google Docs — what they posted, what worked, what didn't, and exactly what YOU should post this week to outperform them. Zero manual work."

## Development

```bash
# Backend only
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend only
cd frontend && npm install && npm run dev
```

## License

Proprietary — Internal use only.
