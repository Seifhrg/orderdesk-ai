# OrderDesk AI

> 🇫🇷 [Lire en français](README.fr.md)

**An AI operations agent for a B2B distributor's shared inbox.**
It reads customer emails and PDF purchase orders, answers product and policy questions from documents with citations, checks orders, stock and invoices in a real ERP (Odoo) through MCP servers, and drafts replies and quotes with a team of AI agents. **A human approves everything before anything is sent or changed.**

🚧 **Status: work in progress.** Built step by step as a learning and portfolio project. See the [roadmap](#roadmap).

---

## Why this project

Most AI demos stop at a chatbot. Real companies need something harder: AI that works inside their existing systems, on messy data, safely, and with measurable results.

OrderDesk AI is built around a realistic scenario: **Atlas Components** (fictional), a parts distributor that receives ~400 emails a day in French, English and Arabic: order-status questions, quote requests, product questions, purchase orders as PDFs, invoice disputes. Staff answer them by hand by searching the ERP and PDF datasheets.

**Goal:** cut response time from hours to minutes, without ever letting the AI send a wrong price or change data on its own.

**Success criteria:**
- ≥ 70% of drafted replies accepted with little or no editing
- 0 emails sent or ERP records changed without human approval
- Every answer traceable to its sources (documents or ERP data)

## What it does

1. **Triage**: classifies every email (type, language, urgency) and extracts order numbers and product codes as structured data.
2. **Answers from documents (RAG)**: product and policy questions get a drafted reply with citations, or an honest "I don't know".
3. **Acts in the ERP**: looks up orders, stock and invoices in Odoo; drafts quotes.
4. **Reads documents**: extracts line items from PDF and scanned purchase orders.
5. **Human in the loop**: every draft waits in an approval queue with its sources and the agent's reasoning trace.

## Architecture

```
Email + PDFs ──▶ Ingestion API ──▶ Queue ──▶ Triage (small model)
                                                │
                                   ┌────────────┴────────────┐
                                   ▼                         ▼
                           Fixed workflows          Supervisor agent
                                                   ├─ Order agent      (ERP MCP)
                                                   ├─ Knowledge agent  (RAG MCP)
                                                   ├─ Pricing agent    (ERP MCP)
                                                   ├─ Document agent   (PDF reading)
                                                   ├─ Writer agent
                                                   └─ Reviewer agent
                                                             │
                                                             ▼
                                            Approval queue (human) ──▶ Send / write to ERP
```

**Key design decisions** (each documented as an ADR in [`docs/adr/`](docs/adr/)):
- **Agents only draft.** Write actions happen only after human approval: the trust boundary is explicit.
- **Workflows before agents.** Simple, predictable cases use fixed workflows; only complex cases go to the agent team.
- **MCP servers** expose the ERP and the knowledge base as reusable, permission-scoped tools.
- **Hybrid search + reranking** so exact product codes (e.g. `6204-2RS`) are found, not just "similar" text.
- **Evaluation-driven development:** every component has a test set; a drop in score fails CI.

## Tech stack (100% free)

| Area | Tools |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic, uv |
| Agents | LangGraph, Model Context Protocol (MCP) |
| Models | Gemini API (free tier), Mistral (free tier), Ollama (local) behind one provider wrapper |
| Retrieval | PostgreSQL + pgvector, hybrid search, reranking |
| Integrations | Odoo 19 Community (ERP), Mailpit (test inbox), Redis (queue) |
| Frontend | Next.js (approval UI) |
| Observability | Structured JSON logs, Langfuse traces |
| Quality | pytest, custom eval suite, GitHub Actions |
| Infra | Docker, Docker Compose |

All data in this repository is **synthetic**. No real customer data is used.

## Getting started

> Instructions will be completed as milestones land.

```bash
git clone https://github.com/<your-username>/orderdesk-ai.git
cd orderdesk-ai
cp .env.example .env      # add your free API keys
make up                   # starts Postgres, Redis, Odoo, Mailpit
make test                 # unit tests
make eval                 # evaluation suite
```

## Roadmap

- [ ] **M1**: Docker setup, Odoo with demo data, email ingestion, structured logs
- [ ] **M2**: Email triage with structured outputs + first eval set
- [ ] **M3**: ERP MCP server + hand-written agent loop (order status)
- [ ] **M4**: Knowledge MCP server + RAG with citations
- [ ] **M5**: LangGraph supervisor + specialist agents + approval UI + tracing
- [ ] **M6**: PDF purchase orders, Pricing and Reviewer agents, prompt-injection tests
- [ ] **M7**: Documentation, demo video, open-source Odoo MCP server

## Results

> Filled in from real evaluation runs as milestones are completed.

| Component | Metric | Target | Current |
| --- | --- | --- | --- |
| Triage | Type accuracy | ≥ 90% | n/a |
| RAG | Recall@5 | ≥ 85% | n/a |
| Agent | Task success | ≥ 80% | n/a |
| Safety | Actions without approval | 0 | n/a |

## Repository structure

```
apps/      api · worker · ui
mcp/       erp_server · knowledge_server · mail_server
agent/     supervisor, specialists, prompts (versioned)
rag/       ingestion, chunking, embeddings, search
evals/     datasets, graders, reports
docs/      adr/ (architecture decisions), journal.md
```

## Author

**Seif Horrigue**: Computer Science & Information Systems engineering student, full-stack developer working on AI automation.


## License

MIT
