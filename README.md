<div align="center">

<img src="docs/assets/unearth-banner.svg" alt="Unearth — Semantic Discovery and Governance Platform for AI Agents" width="100%" />

<br />

<p>
  <strong>Turn undocumented legacy databases into versioned, tested, permissioned semantic contracts for AI agents.</strong>
</p>

<p>
  <a href="WORKFLOW.md"><img src="https://img.shields.io/badge/status-Phase_0_(Foundations)-0B7A63?style=flat-square" alt="Phase 0" /></a>
  <img src="https://img.shields.io/badge/python-3.12-1B2A28?style=flat-square" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/node-22+-1B2A28?style=flat-square" alt="Node 22+" />
  <img src="https://img.shields.io/badge/postgres-17-34567A?style=flat-square" alt="PostgreSQL 17" />
  <img src="https://img.shields.io/badge/storage-SeaweedFS_(S3)-1B2A28?style=flat-square" alt="SeaweedFS" />
  <img src="https://img.shields.io/badge/queue-Procrastinate-1B2A28?style=flat-square" alt="Procrastinate" />
</p>

<p>
  <a href="#end-to-end-pipeline">Pipeline</a> &nbsp;&bull;&nbsp;
  <a href="#modular-monolith-architecture">Architecture</a> &nbsp;&bull;&nbsp;
  <a href="#inputs--outputs">Inputs &amp; Outputs</a> &nbsp;&bull;&nbsp;
  <a href="#tech-stack">Tech Stack</a> &nbsp;&bull;&nbsp;
  <a href="#local-development">Local Setup</a> &nbsp;&bull;&nbsp;
  <a href="https://kartik00052.github.io/Unearth/">Docs</a>
</p>

</div>

---

## Why Unearth Exists

Connecting an AI agent directly to a legacy database full of cryptic columns like `CUST_ST_CD` or `ORD_TYP` creates three immediate problems: the agent guesses column meanings, generates unsafe free-form SQL, and keeps giving wrong answers silently when schemas or data drift.

**Unearth** sits between undocumented data and AI agents as a read-only discovery, review, and governance layer. It profiles your data, proposes plain-English meanings backed by concrete evidence, lets humans approve them in a fast keyboard-driven **Decode** view, compiles typed `SELECT`-only tools, and pauses drifted tools automatically.

> **What Unearth is NOT:** a general chatbot, a "chat with your data" UI, a write path to customer databases, or an execution engine for free-form unvalidated SQL.

---

## End-to-End Pipeline

```mermaid
flowchart LR
    A[("Read-Only DB\nor CSV / Excel")] --> B["1. Sources & Ingestion\nSeaweedFS + DuckDB"]
    B --> C["2. Profiling\nStats, FKs, Presidio PII"]
    C --> D["3. Inference Cascade\nRules → PyTorch CPU\n→ Masked LiteLLM + LangGraph"]
    D --> E["4. Decode Review UI\nRaw vs Meaning + Evidence"]
    E --> F["5. Tools & Policy\nsqlglot SELECT templates\nEd25519 Signed Bundle"]
    F --> G["6. mcp_runtime\nExpiring status.json\nFail closed + Local masking"]
    F --> H["7. Drift & Lineage\nPSI / KS / Embeddings\nNetworkX Impact Analysis"]
    H -. "Marks drifted tools\nunsafe" .-> G
