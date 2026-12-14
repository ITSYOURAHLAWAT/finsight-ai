# FinSight AI

**Agentic financial intelligence & due-diligence platform.** Upload annual
reports and filings; get structured metrics, cited answers, cross-period
comparisons, and evidence-backed due-diligence reports — every number traced
to its document and page.

> Original portfolio project. It does not reproduce or claim access to any
> employer's proprietary technology.

## Status

Stage 1 (document intelligence foundation) in progress. See
[`docs/DECISIONS.md`](docs/DECISIONS.md) for the decision/status log and
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the design.

## Quick start

Prerequisites: Docker Desktop (or a local Python 3.10+ / Node 22 toolchain).

```bash
cp .env.example .env          # mock mode by default — no API key needed
docker compose -f infra/docker-compose.yml up --build
# web: http://localhost:3000   api: http://localhost:8000/api/v1/health
```

Without Docker:

```bash
# backend (from apps/api)
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload                          # http://localhost:8000

# frontend (from apps/web)
npm install && npm run dev                             # http://localhost:3000
```

## Layout

| Path | What |
|---|---|
| `apps/api` | FastAPI modular monolith (routes/services/domain/infra/agents) + `worker.py` |
| `apps/web` | Next.js + TypeScript + Tailwind frontend |
| `eval/` | Golden dataset + evaluation harness (Stage 2) |
| `infra/` | Docker Compose stack (Postgres, Qdrant, api, worker, web) |
| `docs/` | Architecture, decisions, limitations |

## Principles

- **Evidence first:** every extracted metric cites document, page, and source passage.
- **Never invent:** missing values are reported as missing; insufficient evidence is a first-class answer.
- **Verify before you trust:** deterministic checks run before LLM judgement; humans can reject results.
- **Mock-first:** the whole system runs offline with deterministic mock providers; live Gemini is opt-in via env config.
- **Measured, not claimed:** evaluation numbers come from the golden-set harness or they are labelled targets.
