# AI Support Desk

Fullstack pet project for AI-assisted customer support automation. The app accepts a customer ticket, analyzes it with an LLM-compatible client, estimates priority and sentiment, generates tags, and drafts a support reply. It is designed as a small production-style system that demonstrates backend, frontend, database, DevOps, and LLM integration skills.

## Highlights

- FastAPI REST API with typed Pydantic schemas.
- LLM integration through an OpenAI-compatible chat completions endpoint.
- Deterministic local fallback, so the project works without an API key.
- SQLAlchemy persistence with SQLite by default and PostgreSQL support through `DATABASE_URL`.
- React + Vite frontend with a working ticket analysis workflow.
- Docker Compose stack with backend, frontend, PostgreSQL, and Redis.
- CI pipeline for backend tests and frontend build.

## Tech Stack

**Backend:** Python, FastAPI, Pydantic, SQLAlchemy, HTTPX  
**Frontend:** React, Vite, JavaScript, HTML, CSS  
**Database:** SQLite for local development, PostgreSQL-ready configuration  
**Infrastructure:** Docker, Docker Compose, GitHub Actions, Linux-friendly setup  
**AI:** OpenAI-compatible LLM API with offline fallback logic

## Project Structure

```text
ai-support-desk/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   └── schemas/
│   └── tests/
├── frontend/
│   └── src/
├── .github/workflows/
└── docker-compose.yml
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URL: `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## Environment Variables

Create `backend/.env` from the example below:

```env
APP_ENV=development
DATABASE_URL=sqlite:///./support_desk.db
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

When `OPENAI_API_KEY` is empty, the backend uses a local rules-based analyzer. This makes the demo stable for local review and CI.

## Docker

```bash
docker compose up --build
```

Services:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## API

### Analyze a ticket

```http
POST /api/tickets/analyze
Content-Type: application/json
```

```json
{
  "title": "Payment failed after subscription upgrade",
  "message": "Our business account was charged twice and the dashboard is unavailable.",
  "customer_tier": "business",
  "product_area": "billing"
}
```

Response:

```json
{
  "id": 1,
  "summary": "Customer reports double charge and dashboard outage after upgrade.",
  "priority": "urgent",
  "sentiment": "negative",
  "tags": ["billing", "subscription", "dashboard"],
  "suggested_reply": "Hi, thanks for reporting this...",
  "escalation_required": true
}
```

## Testing

```bash
cd backend
pytest
```

```bash
cd frontend
npm run build
```

## Why This Project Exists

This repository is built to demonstrate the same skills listed in my CV:

- backend and fullstack development;
- REST API design;
- LLM integrations for business process automation;
- PostgreSQL-ready database architecture;
- Dockerized deployment;
- CI/CD mindset;
- production service thinking: validation, fallbacks, health checks, tests, and clear documentation.

