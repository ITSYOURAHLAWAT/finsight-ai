# ARCHITECTURE — FinSight AI

FinSight AI turns unstructured financial PDFs (annual reports, 10-Ks, quarterly
statements, earnings decks) into structured, searchable, **evidence-backed**
financial intelligence. Core invariant: every important claim traces to a
document + page + evidence passage; missing values are reported as missing,
never invented.

Decisions record: [DECISIONS.md](DECISIONS.md). Product brief: `MASTER_PROMPT.md`.

## Shape

Modular monolith — no microservices. Postgres is the source of truth; Qdrant
holds only vectors + payload mirrors keyed by chunk UUID and is rebuildable
from Postgres. A DB-backed job queue (`processing_jobs`, claimed with
`FOR UPDATE SKIP LOCKED`) replaces Celery/Redis.

```
Next.js web (apps/web) ──REST──▶ FastAPI api (apps/api)
                                  ├─ api/routes   thin HTTP layer
                                  ├─ services     use-cases
                                  ├─ domain       metric ontology, normalisation, verification rules
                                  ├─ infra        providers (llm/embed/vlm/ocr/rerank), storage, qdrant
                                  ├─ agents       LangGraph graph (Stage 3)
                                  ├─ models       SQLAlchemy 2 async
                                  └─ core         config, logging, security
worker.py ──▶ same services, claims jobs from Postgres
Postgres (source of truth) · Qdrant (vectors) · local/object storage (files)
```

## Providers (decision 2026-12-15)

Gemini first, provider-agnostic interfaces, deterministic mock implementations
so everything runs/tests with no key and no spend. Keys only via env vars.
Every call logged to `llm_calls` (tokens, est. cost, latency) and cached by
(content hash, model, prompt version). Configurable ceilings:
tokens/run, calls/document, daily cost.

## Data model highlights

- Money is `DECIMAL`, never float. Scale (`ones|thousands|millions|billions`),
  currency, raw label, and period (`FY|Q1..Q4|H1|H2|LTM|custom` + dates) are
  explicit on every extracted metric. Raw values are preserved alongside
  normalised ones.
- Restatements are new rows (`supersedes_metric_id`), never in-place edits.
- `evidence_snippets` are immutable; metrics/claims cite them by FK.
- Comparability is a *check*, not an assumption: same company, currency,
  normalised scale, period type/definition, metric definition.
- `users`/`owner_id` from the first migration (single-user mode, Stage 1).

## Document pipeline

Upload (magic-byte + size/page validation, SHA-256 dedupe) → classify →
parse per page (PyMuPDF text layer → table extraction → OCR if thin → VLM
page image if still unreadable, budget-capped) → chunk → structured metric
extraction (schema-validated LLM output, one repair retry) → deterministic
validation (scale sanity, accounting-identity checks) → embed + FTS index.
Failures recorded with taxonomy codes, never swallowed. Idempotent by content
hash + parser/model versions.

PyMuPDF is primary; Docling is an optional Docker-side parser to be evaluated
on golden tables during the Stage 1 spike — evaluation decides, not hype.

## Retrieval (Stage 2)

Document-aware chunking (sections/pages; tables as Markdown + row JSON) with
rich metadata → dense (Qdrant) + BM25 (Postgres FTS) → Reciprocal Rank Fusion
→ capped reranking → token-budgeted context packing. Answers are typed claims
(`disclosed_fact | calculated | interpretation | undeterminable`) with
citations to document+page, calculations recomputed server-side, and an
explicit insufficient-evidence response path. Uploaded text is untrusted data:
delimited as data, never instructions; tools chosen by application code only.

## Agents (Stage 3) — honest version

Four roles in one explicit LangGraph workflow with typed state and a Postgres
checkpointer; only the Analyst reasons freely with an LLM.

1. **Document Intelligence** — mostly deterministic pipeline (above).
2. **Financial Analyst** — LLM over verified metrics + retrieved evidence;
   emits typed, citation-bound claims only.
3. **Verification** — deterministic rules first (citation exists? arithmetic?
   comparable?), LLM adjudication second. Can reject → one revision loop →
   human interrupt.
4. **Reporting** — renders reports/Excel from accepted claims only; may not
   introduce new numbers.

## Evaluation

Golden v1 = 3–5 public SEC EDGAR filings with manifest (URL, dates, SHA-256),
hand-verified metrics and page-level QA gold. Metrics: extraction field
precision/recall/F1, numerical accuracy, Recall@K, MRR, nDCG, citation
precision/completeness, unsupported-claim rate, latency, cost/document.
Shared failure taxonomy: `OCR_FAILURE`, `TABLE_BOUNDARY`, `WRONG_PERIOD`,
`UNIT_SCALE_ERROR`, `WRONG_RETRIEVAL`, `MISSING_EVIDENCE`, `CALC_ERROR`,
`HALLUCINATED_CLAIM`, `INVALID_STRUCTURED_OUTPUT`, `AGENT_EXECUTION_FAILURE`,
`DOC_PARSE_FAILURE`, `PROVIDER_ERROR`. Targets are labelled targets; results
are only what `eval/run_eval.py` measures.

## Security baselines

Magic-byte upload validation with size/page caps; storage outside webroot,
keys from content hash; owner-scoped queries; secrets via env only; logs carry
IDs/hashes/durations — never document text; LLM calls have timeouts, bounded
retries, and schema validation before persistence; documents treated as
untrusted data (prompt-injection hardening in retrieval/generation).

## Stages

1. **Document intelligence foundation** — scaffold, upload, parsing, OCR/VLM
   fallbacks, structured extraction with evidence.
2. **Advanced RAG** — chunking, hybrid retrieval, reranking, cited QA, golden eval.
3. **Agentic intelligence** — LangGraph, verification, human review, comparison,
   report + Excel export.
4. **Evaluation & production** — full metrics/CI regression, Langfuse, Docker
   hardening, cloud deployment (target chosen at the Stage 4 gate), docs, demo.
