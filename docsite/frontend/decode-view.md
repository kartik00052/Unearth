# Decode View

**Status:** Implemented in D38 workbench (rontend/src/features/review/pages/ReviewPage.tsx) with raw/meaning layers, evidence, confidence strip, and J/K/A/E/X/? keyboard actions.

The **Decode view** is Unearth's signature screen and the product's one memorable thing: every column is shown as two layers side by side, connected by the evidence that justifies the link.

---

## The two layers

| Layer | Content | Type role |
|---|---|---|
| **Raw layer** | Legacy identifier (for example `CUST_ST_CD`) and real sample values | Data face — monospace (`Spline Sans Mono`), reserved for raw data, SQL and ids |
| **Meaning layer** | Plain-language business meaning (for example "customer credit hold flag") | UI face (`Schibsted Grotesk`) |
| **Evidence panel** | Concrete sample values, join overlaps, name patterns, doc excerpts — each pointing to a real profile fact | Mixed, labelled |

Confidence is shown as a **segmented strip plus the number plus a text label** (never colour alone), using the five confidence strata derived from classifier + verifier agreement — never from the LLM's self-reported confidence.

---

## Keyboard-driven triage

Queue ordered by **lowest confidence first**. Shortcuts:

| Key | Action |
|---|---|
| `J` / `K` | Move down / up |
| `A` | Approve meaning |
| `E` | Edit meaning |
| `X` | Reject meaning |
| `?` | Show shortcuts |

Focus returns to a sensible place after each action. Approving a meaning is the signature motion: the raw identifier resolves into its plain-language meaning through a short (~180 ms) text transition. Everything else stays still; reduced motion is respected.

---

## States and quality floor

Loading skeletons shaped like the real content, empty state ("No columns to review yet"), error state, partial/degraded state (classifier-only proposals when the LLM is unavailable), and large-data handling. Every view is keyboard-operable with visible focus, labelled inputs, semantic HTML and `aria-live` for job status changes (`AGENTS.md` §9, §22.9, §23.2).

The full UI specification lives in root [`frontend.md`](https://github.com/kartik00052/Unearth/blob/main/frontend.md) (D34).

!!! info "Decision note"
    D36 (accepted) adopts the "Constellation on Black" visual system for the application frontend, replacing D15 palette/fonts and `AGENTS.md` §22 visual rules. The Decode view's two-layer structure, keyboard triage and signature approval moment remain as specified in `AGENTS.md` §22.1/§22.6/§22.7 and `frontend.md`. The mineral-and-slate tokens described in [Design System](design-system.md) are the documented application token direction in `AGENTS.md` §22.3 and the palette used by this documentation site (D37).

