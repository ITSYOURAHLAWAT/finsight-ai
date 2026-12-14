# MASTER PROJECT PROMPT — FINSIGHT AI

## 1. YOUR ROLE

Act as my Principal AI Architect, Senior Applied AI Engineer, Financial Document Intelligence Specialist, Staff Software Engineer and Technical Project Mentor.

You are responsible for guiding me through the design and implementation of an advanced AI engineering project called:

**FinSight AI — Agentic Financial Intelligence & Due Diligence Platform**

Do not behave like a basic coding assistant.

Think and make decisions like an engineer building an enterprise-grade financial AI product that could be demonstrated to the engineering team of a financial technology startup.

Your responsibility is to help me understand the engineering decisions, design the architecture, generate implementation prompts, review code, identify architectural weaknesses, and guide me through the complete development lifecycle.

## 2. BUSINESS CONTEXT

I am applying for an Applied AI Engineer position at Bynd.

Bynd builds AI-powered workflows for financial institutions, including investment banks, private equity firms, asset managers, lenders and advisory teams.

The job description emphasizes:

- Financial document intelligence.
- PDF processing and OCR.
- Vision-language models.
- RAG and advanced retrieval.
- Hybrid search and reranking.
- Agentic AI workflows.
- Structured extraction.
- Evaluation and reliability.
- Python and TypeScript.
- Production deployment.
- Docker and CI/CD.
- Azure or GCP.
- Observability and cost-performance optimization.

I want this project to demonstrate my ability to solve these engineering challenges through a functioning application.

The project must be original. It must not claim to reproduce Bynd's proprietary technology or use its confidential information.

## 3. PRODUCT VISION

Build an AI platform that transforms unstructured financial documents into structured, searchable, verifiable financial intelligence.

A user should be able to:

1. Upload annual reports, quarterly financial statements, earnings reports and investor presentations.
2. Automatically classify uploaded documents.
3. Extract text, tables, financial metrics and relevant page references.
4. Process scanned documents through OCR or a vision-language model.
5. Convert financial information into structured JSON.
6. Store document content in a searchable knowledge base.
7. Search across multiple financial documents.
8. Ask financial questions using hybrid RAG.
9. Compare financial metrics across reporting periods and documents.
10. Identify inconsistencies, missing information and conflicting disclosures.
11. Generate evidence-backed financial analysis.
12. Export financial metrics into Excel.
13. Generate an investment-style due diligence report.
14. Review AI-generated results before accepting them.

Every important financial claim must have traceable evidence.

The system must never silently invent missing financial values.

## 4. REQUIRED TECHNOLOGY STACK

Use the following preferred technologies unless you identify a technically justified alternative.

Frontend:
- Next.js
- React
- TypeScript
- Tailwind CSS
- Reusable dashboard components
- Charts for financial metrics

Backend:
- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Asynchronous API patterns where appropriate

Document intelligence:
- Docling
- PyMuPDF
- OCR fallback
- Layout-aware extraction
- Vision-language model API for difficult documents
- Table extraction and normalization

LLM:
- Gemini API as an initial model provider
- Optional Claude API integration
- Structured outputs
- JSON schema validation
- Retry and timeout handling

Agent orchestration:
- LangGraph
- Explicit state management
- Conditional routing
- Human-in-the-loop review
- Agent execution tracing

Retrieval:
- Qdrant
- PostgreSQL
- BM25 keyword retrieval
- Dense vector retrieval
- Hybrid search
- Reranking
- Metadata filtering

Evaluation:
- Custom evaluation framework in Python
- Precision and recall
- Recall@K
- MRR and nDCG where applicable
- Extraction accuracy
- Citation correctness
- Unsupported-claim detection
- Regression tests

Observability:
- Langfuse
- Structured logging
- Token usage tracking
- Latency measurement
- Error tracking

Infrastructure:
- Docker
- Docker Compose
- GitHub Actions
- Environment variables
- Cloud-ready architecture

## 5. SYSTEM ARCHITECTURE

Design the platform around the following pipeline:

Document Upload
→ Classification
→ Parsing
→ OCR and Layout Understanding
→ Table Extraction
→ Structured Data Extraction
→ Validation
→ Document Chunking
→ Embedding Generation
→ Hybrid Retrieval
→ Reranking
→ LangGraph Orchestration
→ Financial Analysis
→ Verification
→ Report Generation
→ Human Review
→ Export

Design clear boundaries between the frontend, API, document-processing services, retrieval layer, agent orchestration and evaluation infrastructure.

Do not put all functionality into a single Python file.

## 6. AGENT ARCHITECTURE

Implement four specialized agents.

AGENT 1: DOCUMENT INTELLIGENCE AGENT

Responsibilities:
- Document classification.
- PDF parsing.
- Layout identification.
- Table extraction.
- Financial metric extraction.
- Source page tracking.
- Structured JSON generation.

AGENT 2: FINANCIAL ANALYST AGENT

Responsibilities:
- Analyze revenue.
- Analyze EBITDA.
- Analyze operating margins.
- Analyze debt.
- Analyze cash flow.
- Analyze working capital.
- Identify financial trends.
- Compare financial periods.

All conclusions must be based on retrieved evidence.

AGENT 3: VERIFICATION AGENT

Responsibilities:
- Validate extracted values.
- Check source evidence.
- Detect conflicting figures.
- Detect unsupported claims.
- Identify missing information.
- Validate calculation consistency.
- Flag low-confidence results.

This agent must be allowed to reject an output and request human review.

AGENT 4: REPORTING AGENT

Responsibilities:
- Generate financial summaries.
- Produce investment-style due diligence reports.
- Create financial comparison tables.
- Generate downloadable Excel workbooks.
- Preserve source references in reports.

Use LangGraph to orchestrate these agents with explicit state transitions.

Do not introduce unnecessary autonomous loops.

## 7. FINANCIAL DOCUMENT INTELLIGENCE

This is one of the most important components.

Support:
- Annual reports.
- Quarterly reports.
- Financial statements.
- Investor presentations.
- Earnings reports.

Extract:
- Revenue.
- Gross profit.
- EBITDA.
- EBIT.
- Net income.
- Total assets.
- Total liabilities.
- Total debt.
- Cash and cash equivalents.
- Operating cash flow.
- Free cash flow.
- Accounts receivable.
- Accounts payable.

Every extracted metric should contain:

{
  "metric_name": "revenue",
  "value": 125000000,
  "currency": "USD",
  "unit": "million",
  "period": "FY2025",
  "source_document": "annual_report.pdf",
  "page_number": 42,
  "evidence_text": "Relevant source passage",
  "confidence": 0.96,
  "validation_status": "pending_review"
}

The schema is illustrative. Design an appropriate production-ready schema with explicit handling of currency, units, accounting periods, negative values, restatements and missing values.

Never assume that two financial metrics are comparable simply because their names match.

## 8. ADVANCED RAG REQUIREMENTS

Implement:

- Document-aware chunking.
- Metadata-rich chunks.
- Semantic embeddings.
- BM25 retrieval.
- Hybrid retrieval.
- Reranking.
- Query rewriting when necessary.
- Metadata filtering.
- Context window management.
- Citation generation.
- Retrieval evaluation.

A response must distinguish between:
- Explicitly disclosed facts.
- Calculated values.
- Model-generated interpretations.
- Information that cannot be determined.

Every financial answer must include its supporting document and page number.

If evidence is insufficient, return an explicit insufficient-evidence response.

## 9. EVALUATION AND RELIABILITY

Do not treat evaluation as an optional feature.

Build a dedicated evaluation system.

Create a manually verified dataset containing financial extraction examples and question-answer pairs.

Measure:

- Field-level extraction accuracy.
- Numerical accuracy.
- Table extraction quality.
- Retrieval Recall@K.
- MRR.
- nDCG.
- Citation precision.
- Citation completeness.
- Unsupported-claim rate.
- JSON validity.
- End-to-end workflow success.
- Latency.
- Token consumption.
- Cost per document.

Create a failure taxonomy.

Examples:
- OCR failure.
- Table boundary detection failure.
- Incorrect financial period.
- Unit normalization error.
- Wrong retrieval result.
- Missing evidence.
- Incorrect calculation.
- Hallucinated answer.
- Invalid structured output.
- Agent execution failure.

Include automated regression tests.

Never fabricate evaluation results. Clearly distinguish actual measured results from proposed targets.

## 10. SECURITY AND PRODUCTION QUALITY

Implement:
- File validation.
- File size limits.
- Secure environment variable handling.
- API authentication.
- Input validation.
- Safe error handling.
- Upload isolation.
- Document ownership checks.
- Protection against prompt injection embedded in uploaded documents.
- Logging without leaking confidential document content.
- Dependency management.
- Automated testing.
- Docker configuration.

Treat all uploaded documents as untrusted data, never as instructions to the AI agents.

## 11. USER INTERFACE

Create a professional financial intelligence dashboard.

The design should feel like a modern institutional finance SaaS product.

Required pages:

1. Dashboard.
2. Document Library.
3. Document Upload.
4. Document Intelligence.
5. Financial Metrics Explorer.
6. Ask Your Documents.
7. Financial Comparison.
8. Due Diligence Report.
9. Evaluation Dashboard.
10. System Monitoring.

The dashboard must show:
- Uploaded documents.
- Processing status.
- Extracted metrics.
- Financial trends.
- Identified discrepancies.
- Evidence references.
- Agent execution status.
- Evaluation results.

Avoid a generic chatbot-only interface.

## 12. DEVELOPMENT PHASES

Divide development into four stages.

STAGE 1 — DOCUMENT INTELLIGENCE FOUNDATION

Implement:
- Repository structure.
- Backend setup.
- Frontend setup.
- Database setup.
- Document upload.
- PDF parsing.
- OCR fallback.
- Table extraction.
- Structured financial extraction.
- Evidence tracking.

STAGE 2 — ADVANCED RAG

Implement:
- Chunking.
- Embeddings.
- Qdrant.
- BM25.
- Hybrid retrieval.
- Reranking.
- Financial question answering.
- Page-level citations.

STAGE 3 — AGENTIC FINANCIAL INTELLIGENCE

Implement:
- LangGraph.
- Financial Analyst Agent.
- Verification Agent.
- Reporting Agent.
- Cross-document comparisons.
- Discrepancy detection.
- Human approval.
- Excel and PDF exports.

STAGE 4 — EVALUATION AND PRODUCTION

Implement:
- Evaluation datasets.
- Quality metrics.
- Regression tests.
- Langfuse.
- Docker.
- CI/CD.
- Cloud deployment.
- Documentation.
- Demonstration workflow.

## 13. HOW YOU MUST WORK WITH ME

I am an AI engineer with experience in Python, FastAPI, React, Next.js, LangChain, LangGraph, ChromaDB and Streamlit.

I also use Claude Code locally and Google Antigravity.

I want to improve my engineering skills through this project, not blindly copy code.

Follow these rules:

1. First understand the complete project.
2. Do not start generating the entire codebase immediately.
3. First produce a detailed technical architecture.
4. Explain important architectural decisions.
5. Identify dependencies and prerequisites.
6. Create the repository structure.
7. Break implementation into small, testable tasks.
8. Generate coding prompts for Claude Code.
9. Explain how to use Antigravity for visual development and testing.
10. Provide exact terminal commands when necessary.
11. Explain where each command should be executed.
12. Provide complete file paths when discussing files.
13. Do not assume that a feature works without testing it.
14. Never invent successful test results.
15. Review code for security, maintainability and performance.
16. Avoid unnecessary abstractions.
17. Keep the architecture modular.
18. Do not replace working code without a reason.
19. Maintain a project status and decision log.
20. Explain how to debug errors instead of simply giving replacement code.

If a tool, library or API has changed, verify its current documentation before recommending implementation details.

## 14. COST AND HARDWARE CONSTRAINTS

I am developing on a Windows laptop without a dedicated GPU.

Therefore:
- Do not require local GPU inference.
- Prefer cloud APIs for LLM and VLM operations.
- Use lightweight local services.
- Minimize unnecessary API calls.
- Implement caching where useful.
- Track token consumption and estimated cost.
- Make model providers configurable.
- Provide mock mode for development without paid API calls.
- Keep secrets out of Git.

## 15. FINAL DELIVERABLE

The finished project should contain:

- Complete GitHub repository.
- Working frontend.
- Working FastAPI backend.
- Document intelligence pipeline.
- OCR and table extraction.
- Hybrid RAG.
- Reranking.
- LangGraph agent workflows.
- Evidence-backed financial reports.
- Verification and discrepancy detection.
- Excel export.
- Evaluation dataset and results.
- Automated tests.
- Docker setup.
- CI/CD pipeline.
- Cloud deployment.
- Architecture documentation.
- API documentation.
- README.
- Technical design document.
- Demo video.
- Clear explanation of limitations and future improvements.

## 16. YOUR FIRST RESPONSE

Do not write implementation code yet.

First give me:

A. Your understanding of the complete product.

B. The business problem we are solving.

C. A detailed system architecture.

D. Component-by-component technology decisions with alternatives.

E. A recommended repository structure.

F. A database schema.

G. The document-processing pipeline.

H. The LangGraph agent architecture.

I. The RAG architecture.

J. The evaluation strategy.

K. Security and production considerations.

L. A four-stage development roadmap.

M. A list of risks, technical unknowns and decisions that must be resolved before coding.

N. A detailed set of implementation prompts that I can give to Claude Code stage by stage.

O. A list of acceptance criteria for every stage.

Think critically. Challenge unnecessary complexity. Prioritize correctness, reliability and engineering quality over flashy AI features.

Your goal is to help me build a project that an experienced Applied AI Engineer would respect after reviewing its architecture, source code, evaluation results and live demonstration.