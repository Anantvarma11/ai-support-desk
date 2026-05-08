# AI Support Desk

A full-stack AI-powered support platform that lets users chat with an intelligent assistant, automatically triages issues by severity, and creates tickets in Zammad when human intervention is needed.

Built with **FastAPI**, **React**, **Google Gemini**, and **Zammad**.

---

## Features

- **AI Chat Interface** — Users describe their issue in natural language and get step-by-step troubleshooting from Gemini
- **Automatic Ticket Creation** — When the AI detects a critical or unresolved issue, it creates a Zammad ticket automatically
- **Severity Detection** — Every message is classified as LOW, MEDIUM, or HIGH severity with color-coded badges
- **Smart Tagging** — Issues are auto-tagged (e.g. `network`, `vpn`, `permissions`) for easy filtering in Zammad
- **Webhook API** — External systems can send ticket payloads via `POST /webhook` for AI-powered responses
- **Real-time Health Monitoring** — Frontend shows live backend and AI connectivity status

## Architecture

```
┌─────────────┐       ┌──────────────┐       ┌─────────────────┐
│   React UI  │──────▶│  FastAPI API  │──────▶│  Google Gemini  │
│  (Vite +    │       │  /chat        │       │  (AI Responses) │
│  Tailwind)  │       │  /webhook     │       └─────────────────┘
│  :3000      │       │  :8000        │
└─────────────┘       └──────┬───────┘
                             │
                             ▼
                      ┌──────────────┐
                      │   Zammad     │
                      │  (Ticketing) │
                      │  :8080       │
                      └──────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, Vite 6, Tailwind CSS 4, Lucide Icons |
| Backend | Python, FastAPI, Uvicorn, httpx |
| AI | Google Gemini API (gemini-2.5-flash) |
| Ticketing | Zammad (Docker Compose — Postgres, Redis, Elasticsearch) |
| Deployment | Docker, Docker Compose, nginx |

## Quick Start

### Prerequisites

- Python 3.10+ 
- Node.js 18+
- Docker & Docker Compose (for Zammad)
- Google Gemini API key

### 1. Clone and configure

```bash
git clone https://github.com/Anantvarma11/ai-support-desk.git
cd ai-support-desk
```

Copy the environment file and add your keys:

```bash
cp ai-backend/.env.example ai-backend/.env
```

```env
GEMINI_API_KEY=your_gemini_api_key
ZAMMAD_TOKEN=your_zammad_api_token
ZAMMAD_URL=http://localhost:8080
AI_MODEL=gemini-2.5-flash
```

### 2. Run everything

```bash
# Start all services (Zammad + Backend + Frontend)
python start_all.py

# Or start individually
python start_all.py backend    # FastAPI on :8000
python start_all.py frontend   # Vite dev server on :3000
python start_all.py zammad     # Zammad on :8080
```

### 3. With Docker (production)

```bash
docker compose up --build
```

This starts the FastAPI backend and React frontend with nginx reverse proxy.

## API Reference

### `POST /chat`

Send a chat message and get an AI response. Automatically creates a Zammad ticket when needed.

```json
// Request
{
  "message": "My VPN keeps disconnecting every 5 minutes",
  "email": "user@company.com"
}

// Response
{
  "reply": "Here are some steps to troubleshoot your VPN...",
  "severity": "MEDIUM",
  "tags": ["vpn", "network"],
  "create_ticket": true,
  "ticket_created": true,
  "ticket_id": 42
}
```

### `POST /webhook`

Receive ticket payloads from external systems.

```json
// Request
{
  "ticket_id": null,
  "subject": "Email not syncing",
  "description": "Outlook has not synced for 2 days",
  "customer_email": "user@company.com"
}
```

### `GET /health`

Returns backend status and integration health.

## Project Structure

```
ai-support-desk/
├── ai-backend/
│   ├── app/
│   │   ├── core/config.py          # Environment & settings
│   │   ├── models/schemas.py       # Pydantic request/response models
│   │   ├── routes/chat.py          # POST /chat endpoint
│   │   ├── routes/webhook.py       # POST /webhook endpoint
│   │   ├── services/ai_service.py  # Gemini API integration
│   │   └── services/zammad_service.py  # Zammad REST client
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/             # React UI components
│   │   ├── api.js                  # API client
│   │   └── App.jsx                 # Main app with routing
│   ├── Dockerfile
│   ├── nginx.conf
│   └── vite.config.js
├── zammad-docker-compose/          # Zammad ticketing stack
├── docker-compose.yml              # Production orchestration
└── start_all.py                    # Dev startup script
```

## License

MIT
