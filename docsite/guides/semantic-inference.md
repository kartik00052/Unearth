# Semantic Inference Cascade

**Implementation phase: Phase 3 — Meaning inference + review. Planned, not yet implemented.**

Unearth **cascades, it does not call the LLM by default**. Each proposed meaning carries evidence pointing to real profile facts, a calibrated confidence, and an `unknown` option.

---

## The cascade

```mermaid
flowchart LR
    P["Profile facts"] --> R["1. Rules<br/>name patterns, type hints"]
    R -->|"ambiguous"| C["2. PyTorch CPU MLP<br/>25 semantic labels, calibrated"]
    C -->|"below abstain threshold"| U["unknown"]
    C -->|"ambiguous"| L["3. LiteLLM gateway<br/>MaskedPayload, structured output"]
    L --> G["4. LangGraph<br/>propose → verify → score"]
    G --> H["5. Human review<br/>approve / correct / reject"]
    H -->|"training signal later"| C
```

1. **Rules** — name patterns, type hints and profile facts give high-confidence matches cheaply.
2. **Classifier** — a small CPU-friendly PyTorch MLP over a fixed 25-label semantic-type taxonomy (D10, D31). Training lives in `backend/ml/` and is **never** imported by the API; the API only loads versioned artifacts.
3. **Calibration and abstain** — post-hoc calibration (for example temperature scaling) on a validation split, with reliability and expected calibration error reported by script into `docs/results/`. Below a validation-chosen threshold, the classifier abstains. Splits are **by schema/database**, never by individual column or row, to avoid near-duplicate leakage.
4. **LLM (ambiguous columns only)** — all calls go through `modules/semantics/llm/gateway.py` (LiteLLM; D31) with structured output matching a Pydantic schema, temperature 0, bounded retries, a timeout and a circuit breaker. Prompts live in `modules/semantics/prompts/*.yaml` with a version field; model names come from configuration. If the LLM is unavailable, degrade to classifier-only proposals marked `degraded=true` with lower confidence.

---

## LangGraph propose / verify

State is a typed object; nodes are small and single-purpose (`AGENTS.md` §11):

- **Evidence gathering** is a separate node from **proposing meaning**; **verification** is a separate node from proposing. Proposer and verifier do not share a prompt or reasoning.
- **Confidence** = f(classifier probability, verifier agreement, evidence strength). Never use the LLM's self-reported confidence as the score.
- Proposals record: meaning, evidence list (each pointing to a real profile fact), confidence, model/prompt/artifact versions, and an `unknown` flag.
- Loops are bounded (max iterations, tokens, time) with an explicit failure state. Pending reviews are normal Postgres rows, not paused graphs.
- Customer-source text is **untrusted input** and never concatenated into instructions; instructions and data stay in separate labelled sections.

## Review and training signal

Human approvals and corrections persist and become training signal later. Approving a meaning emits a `SemanticMapApproved` event; semantic map records are versioned and immutable once approved (a change creates a new version). See [Decode View](../frontend/decode-view.md) for the signature approval interaction.

