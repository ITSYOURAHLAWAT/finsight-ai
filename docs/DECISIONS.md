# DECISIONS — FinSight AI

Decision and status log. Newest decisions at the bottom of each section.
Format: `YYYY-MM-DD — Decision — Rationale / Consequences`

---

## 1. Gemini API, mock mode, and budget (2026-12-15)

- **Decision:** Gemini API is the initial LLM/VLM/embedding provider. The code
  stays provider-agnostic: all model access goes through provider interfaces
  (`LLMProvider`, `EmbeddingProvider`, `VLMProvider`, `OCRProvider`,
  `RerankerProvider`) in `apps/api/app/infra/`, selected by configuration.
  Claude support is optional and later. A deterministic **mock provider** is a
  first-class implementation: the full pipeline must run and pass tests with
  **no API key and zero spend**.
- **Decision:** API keys live only in environment variables (`.env`, gitignored;
  `.env.example` documents names only). No secret is ever committed to Git.
- **Decision:** Minimal API usage from the start, with configurable spending
  limits in settings (`FINSIGHT_MOCK_MODE`, `FINSIGHT_LLM_PROVIDER`,
  `FINSIGHT_MAX_TOKENS_PER_RUN`, `FINSIGHT_MAX_CALLS_PER_DOCUMENT`,
  `FINSIGHT_DAILY_COST_LIMIT_USD_EST`). Every provider call is recorded in the
  `llm_calls` ledger (Stage 1) and cached by content hash + model + prompt
  version. The API key itself is configured by the project owner separately and
  is not part of any commit.
- **Consequence:** Model names are configuration, never hardcoded in domain
  logic. Current Gemini model IDs must be verified against provider docs at the
  stage where a live provider is first switched on.

## 2. Single-user now, multi-user-ready schema (2026-12-15)

- **Decision:** Stage 1 ships a **single-user** deployment. No real
  authentication complexity (no OAuth, no password-reset flows, no RBAC) in
  Stage 1.
- **Decision:** The database is nevertheless designed multi-user-ready from the
  first migration: a `users` table exists, documents/runs carry `owner_id`,
  and every query is scoped by owner. Stage 1 uses a trivial dev identity
  (single seeded local user, `FINSIGHT_SINGLE_USER_MODE=true`); swapping in real
  session/JWT auth later changes only the API layer, not the schema.
- **Consequence:** Ownership checks are built and tested from day one (a second
  user's data is never visible), without spending Stage 1 time on auth UX.

## 3. Golden documents: public SEC EDGAR filings (2026-12-15)

- **Decision:** The evaluation/golden dataset uses publicly available
  **SEC EDGAR** filings (10-K / 10-Q / earnings exhibits). Small and manually
  verified beats large and unverified: target 3–5 filings, 2–3 companies ×
  2 periods, plus one scanned-page case for OCR/VLM.
- **Decision:** Every golden document is recorded in a manifest with source
  URL, filing date, reporting period, and SHA-256. Expected metrics and QA
  gold evidence are page-level. No evaluation number is ever reported unless
  measured by `eval/run_eval.py`; targets are labelled as targets.
- **Consequence:** Golden set construction lands in Stage 2 (Prompt 10), but
  Stage 1 parser/extraction tests use small synthetic fixtures plus, once
  downloaded, one real EDGAR filing kept out of git if size/licensing demands
  it (manifest + downloader script instead).

---

## Architecture consistency check (2026-12-15)

The three decisions above were checked against `docs/ARCHITECTURE.md`:

| Decision | Consistent? | Where it lands |
|---|---|---|
| Provider-agnostic + mock-first + env secrets + spend limits | Yes — already the design (provider layer, mock mode, `llm_calls` ledger, caching are core requirements, not add-ons) | Stage 1 Prompts 5–6 implement interfaces + mocks + ledger; config flags exist from Prompt 1 |
| Single-user, ownership-ready schema | Yes — schema already carries `users`/`owner_id`; only the auth *mechanism* is simplified for Stage 1 | Stage 1 Prompt 2 (dev identity) instead of full auth |
| SEC EDGAR golden set with provenance manifest | Yes — matches the evaluation design exactly | Stage 1: fixtures; Stage 2 Prompt 10: golden_v1 manifest + metrics |

No architectural change was required. Scope is unchanged: four stages,
modular monolith, evidence-first, deterministic verification before LLM
judgement, no microservices, no local GPU inference.

## Deviations / deferrals recorded during implementation

- 2026-12-15 — **Langfuse deferred to Stage 4 (Prompt 14).** The full Langfuse
  stack (its own Postgres/ClickHouse/Redis) is heavy on a laptop and cannot be
  verified before it has traces to show. Compose will carry a documented,
  commented placeholder instead of a broken service. Observability in
  Stages 1–3 = structured logs + `llm_calls` ledger.
- 2026-12-15 — **Local Python is 3.10; Docker/CI target 3.12.** Dependencies
  are pinned to ranges that install on both; Docker (3.12) is the source of
  truth when the daemon is available.

## Status log

- 2026-12-15 — **Stage 1, Prompt 1 (scaffold) implemented and tested locally.**
  Measured on this machine (Python 3.10 venv, Node 22): backend deps install
  clean; `ruff check` clean; `mypy --strict` clean (16 files); `pytest` 2/2
  passed (health route + mock/secret-free config defaults; 2 upstream
  deprecation warnings from fastapi/starlette telemetry, not project code);
  worker boots and logs its mock/idle startup event; frontend `eslint`,
  `tsc --noEmit`, and `next build` all pass (Next 15.5.29, React 19.3.1,
  Tailwind 4.3.5); `docker compose config` validates.
  Nothing committed to git yet.
- 2026-12-15 — **Docker verified; worker image bug fixed.** First
  `docker compose up` failed in the worker: `can't open file
  '/srv/api/worker.py'`. Root cause: the Dockerfile copied only
  `pyproject.toml` + `app/`, and `worker.py` sits outside the `app` package,
  so neither the `COPY` nor `pip install .` included it (Alembic assets were
  missing too). The queue deferral to Prompt 3 was intentional; the missing
  file was an accidental scaffold bug. Fix: Dockerfile now copies
  `worker.py`/`alembic`/`alembic.ini` explicitly and removes pip build
  artifacts; `.dockerignore` added to both apps. The worker's idle loop was
  replaced with a real readiness probe (Postgres `SELECT 1` + job-queue
  state via `to_regclass`, failures logged by exception type only) — no new
  dependencies. Two related healthcheck defects found and fixed: the worker
  inherited the API's HTTP healthcheck (now an entrypoint-import check), and
  Qdrant's image has no wget/curl so its healthcheck could never pass
  (check removed; `api` depends on `service_started` for Qdrant until
  Stage 2). Measured after rebuild: postgres `(healthy)` and host
  `SELECT 1 -> 1`; worker `(healthy)`, probing `db_ok: true,
  queue_state: not_migrated` every 2s, graceful SIGTERM shutdown verified;
  api `(healthy)` with `/api/v1/health` answering on the host; web serving
  HTTP 200 on :3000; backend `ruff`/`mypy --strict` clean, `pytest` 5/5
  passed (incl. 3 new worker-probe tests). **Prompt 1 acceptance met.
  Prompt 2 not started.**
- 2026-12-15 — **Stage 1 Prompt 1 FINAL VERIFICATION passed; Prompt 1
  complete.** All five Compose services operational (api/postgres/worker
  `(healthy)`, qdrant/web up, every `RestartCount` = 0, no restarting or
  exited containers); endpoint probes green (API JSON, web HTTP 200,
  Qdrant `/healthz`, Postgres `SELECT 1`, worker readiness logs); backend
  `ruff` clean, `mypy --strict` clean (16 files), `pytest` 5/5; frontend
  `eslint`, `tsc --noEmit`, `next build` all pass; 15-minute log scan found
  zero errors/warnings across services; git tree clean of secrets (no
  `.env`, 46 untracked-but-committable files, all required scaffold files
  present). Nothing committed yet — first commit pending owner's go-ahead.
  **Prompt 1 complete; Prompt 2 not started at that point** — reported first,
  per instructions.
- 2026-12-15 — **Prompt 2 preflight + safe scaffold fixes.** Git clean (no
  commits yet, 46 committable files), baseline tests 5/5. All published
  Compose ports changed from `0.0.0.0` to loopback-only (`127.0.0.1`) for
  local development — verified after recreate, Postgres data intact via
  volume. The worker's import-based healthcheck is now explicitly documented
  (compose comment) as an entrypoint **liveness** check only, **not** a
  readiness check; real readiness = the worker's `worker_readiness` probe
  logs. (A shell edit briefly corrupted the compose file's encoding;
  repaired to valid UTF-8 with owner approval, content otherwise intact.)
- 2026-12-15 — **Stage 1, Prompt 2 implemented: users, dev identity,
  ownership scoping.** First Alembic migration `0001_create_users`
  (UUID PK, unique email, nullable `hashed_password` reserved for future
  real auth, `is_active`, timestamps). Single-user dev identity via
  `get_or_create_dev_user` (`FINSIGHT_DEV_USER_EMAIL`, idempotent incl.
  race-safe); `get_current_user` fails closed (401) when single-user mode
  is disabled and rejects inactive users. All owner-scoped queries go
  through `owned_by(...)`; cross-user lookups return 404, never 403.
  Endpoints: `GET /api/v1/me`, `GET /api/v1/users/{id}` (self-only visible).
  Measured: `ruff` clean (B008 ignored — FastAPI `Depends` idiom),
  `mypy --strict` clean (22 files), `pytest` **16/16 passed** including
  real-Postgres scratch-DB tests (migration upgrade→downgrade→upgrade,
  dev-user idempotency, cross-user 404, inactive rejection, fail-closed
  seam) — scratch DBs are created/dropped by fixtures, dev DB untouched by
  tests. One harness bug found and fixed: SQLAlchemy `str(URL)` masks the
  password (`***`), which Alembic then used literally —
  `render_as_string(hide_password=False)` in conftest. Dev DB migrated to
  `0001 (head)` with owner approval (additive only; no downgrade run
  there). Live verification after image rebuild: `/me` returns the seeded
  dev user with no password material, self-lookup 200, other-user 404.
  CI backend job now provisions a Postgres service for the same tests.
  **Prompt 3 not started.** Nothing committed to git yet.
