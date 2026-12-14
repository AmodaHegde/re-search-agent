# Re-Search Agent

A full-stack, multi-agent company research application that builds structured research dossiers with live progress updates and cited sources.

The React frontend streams work from a FastAPI backend. The backend resolves a company identity, runs parallel research workers, synthesizes the results, and caches completed dossiers in SQLite.

## Features

- Entity resolution for company names and domains
- Parallel research across:
  - Company history and details
  - Products and services
  - Open jobs
  - Salary information
  - Company reviews
- Live Server-Sent Events progress from the FastAPI backend
- Structured dossiers with identity, summaries, citations, and information gaps
- SQLite caching for faster repeat searches
- Optional forced refresh to bypass cached research
- Browser-side runtime API settings for open-source deployments
- Configurable worker/synthesizer models and worker step limits
- Standalone CLI mode for generating a dossier JSON file

## Tech Stack

**Frontend**

- React 19
- TypeScript
- Vite
- Tailwind CSS
- Lucide React

**Backend**

- Python 3.13+
- FastAPI
- LangGraph and LangChain
- Pydantic
- SQLite through `aiosqlite`
- Tavily and Firecrawl integrations

## Project Structure

```text
ag-search/
├── backend/
│   ├── app/
│   │   ├── agents/       # LangGraph graph, workers, resolver, synthesizer
│   │   ├── api/          # FastAPI routes
│   │   ├── core/         # Application settings
│   │   ├── schemas/      # Dossier and graph state models
│   │   ├── services/     # SQLite cache
│   │   └── tools/        # Search and crawler integrations
│   ├── run_local.py      # Standalone CLI entry point
│   └── pyproject.toml
└── frontend/
    ├── src/
    ├── package.json
    └── vite.config.ts
```

## Prerequisites

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/)
- Node.js 20 or newer
- npm

At least one configured LLM provider is required. The backend also supports search and crawling providers depending on the research data you want to collect.

## Configuration

Create `backend/.env` from the values below:

```dotenv
# LLM providers
GOOGLE_API_KEY=
ANTHROPIC_API_KEY=

# AWS Bedrock or AWS-compatible model provider
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=us-east-1
FRONTEND_URL=https://your-frontend.example.com

# Search and crawler providers
TAVILY_API_KEY=
FIRECRAWL_API_KEY=

# Model routing
WORKER_MODEL=zai.glm-4.7-flash
SYNTHESIZER_MODEL=zai.glm-4.7-flash

# Guardrails
MAX_WORKER_STEPS=4
MAX_SCRAPED_CHARS=12000
```

All keys are optional in Pydantic settings by default, but enabling a provider without its required credentials may cause a research step to fail. Keep `.env` private and never commit API credentials.

For open-source deployments, API credentials can also be entered in the frontend under **API Settings**. Browser values are kept in `sessionStorage` for the current tab and are sent only to the configured backend for each search. For a separate frontend deployment, copy `frontend/.env.example` to `frontend/.env.local` and set:

```dotenv
VITE_API_BASE_URL=https://your-backend.example.com
```

Do not place provider secrets in `VITE_*` variables: Vite exposes those values to every visitor. Use the runtime settings panel or server-side environment variables for credentials, and serve both services over HTTPS.

The **API Settings** panel supports Google API, Tavily, Firecrawl, AWS credentials and region, worker and synthesizer model names, and the maximum number of worker steps. Runtime values override matching server-side settings for that search. Use **Save for this tab** to persist them in `sessionStorage`, or **Clear** to restore the defaults.

For a separately hosted frontend, add its origin to `FRONTEND_URL` in `backend/.env` so the backend CORS policy allows the deployment.

## Installation

### Backend

From the repository root:

```powershell
cd backend
uv sync
```

### Frontend

In another terminal:

```powershell
cd frontend
npm install
```

## Running the Application

Start the backend from `backend/`:

```powershell
uv run uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

Start the frontend from `frontend/`:

```powershell
npm run dev
```

Open `http://localhost:5173`.

## Running the CLI

Generate a dossier for a company without starting the web interface:

```powershell
cd backend
uv run python run_local.py "Razorpay"
```

Without an argument, the CLI defaults to researching `Stripe`. The result is saved as a JSON file in the backend directory.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Backend health check |
| `GET` | `/api/research/stream?company=Razorpay&refresh=false` | Stream research progress using server-side settings |
| `POST` | `/api/research/stream` | Stream research progress with optional per-request runtime settings |

A `POST /api/research/stream` request accepts JSON in this shape:

```json
{
  "company": "Razorpay",
  "refresh": false,
  "config": {
    "google_api_key": "",
    "tavily_api_key": "",
    "firecrawl_api_key": "",
    "aws_access_key_id": "",
    "aws_secret_access_key": "",
    "aws_region": "us-east-1",
    "worker_model": "zai.glm-4.7-flash",
    "synthesizer_model": "zai.glm-4.7-flash",
    "max_worker_steps": 4
  }
}
```

The research stream emits these Server-Sent Event types:

- `started` - research has begun
- `node_done` - one graph node or worker has completed
- `dossier` - the final structured dossier
- `done` - the stream has completed
- `error` - a research or backend error occurred

Set `refresh=true` in the stream request to bypass the cached dossier.

## Development

From `frontend/`:

```powershell
npm run lint
npm run build
```

From `backend/`:

```powershell
uv run ruff check .
uv run pytest
```

## Cache

The backend creates `backend/cache.db` automatically and stores completed dossiers by query and resolved domain. Delete or refresh the cache entry as needed, or use the frontend's **Force refresh** option to perform fresh research.
