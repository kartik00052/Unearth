# Unearth Frontend — Design & Engineering Specification

> **Status:** approved 2026-12-24 by the human. This file is an explicit exception to `Agents.md` §19
> ("only four Markdown documents at root"); setup, commands, and overall status remain in the root
> `README.md`, `WORKFLOW.md` §14, and `unearth-decisions.md`.

## 1. Thesis: what makes this UI unmistakably Unearth

Unearth is an evidence-driven review tool for experts, not a marketing site or a generic dashboard.
Every screen is built around one idea: **raw legacy data and plain-language meaning are two distinct
layers, and the link between them must be justified by visible evidence.**

The **Decode view** (§6.4) is the product's centre of gravity. Spend design boldness there; keep
every other screen disciplined, dense, and quiet. If a screenshot could belong to any other SaaS
app, it has failed the design test in `Agents.md` §22.2.

**Current repo state (2026-12-24):** Vite + React + TypeScript skeleton only. `frontend/src/`
contains 112 files, of which 105 are 0-byte placeholders in the planned feature structure and 7 are
Vite template leftovers (`App.tsx`, `App.css`, `index.css`, `main.tsx`, `assets/`). No design tokens,
generated client, router, or feature UI exists yet. Everything below is the target state, not a
claim of what is built.

## 2. Design tokens — single source `src/index.css`

Define these once as CSS variables and reference them everywhere; Tailwind theme extends from them.
No hard-coded hex values, font names, or magic spacing numbers in components. Dark mode is
possible by overriding tokens only.

```css
:root {
  /* Neutrals: cool, slightly green-grey, like mineral and slate */
  --limestone:    #ECEFEA;  /* page background */
  --limestone-2:  #E1E6E1;  /* inset regions, table header */
  --surface:      #F6F8F5;  /* raised panels, popovers */
  --bedrock:      #1B2A28;  /* primary text, deep green-slate ink */
  --slate:        #566663;  /* secondary text */
  --rule:         #C9D1CC;  /* borders and dividers */

  /* Action and states */
  --malachite:     #0B7A63; /* primary action, focus ring, approved */
  --malachite-ink: #F3FAF7; /* text on malachite */
  --lapis:         #34567A; /* informational, links in prose */
  --sulphur:       #C99A12; /* needs attention */
  --cinnabar:      #B0352B; /* error, destructive, unsafe */

  /* Confidence strata: low to high (always paired with a number and text label) */
  --strata-1: #B0352B;
  --strata-2: #C9742A;
  --strata-3: #C99A12;
  --strata-4: #7FA05A;
  --strata-5: #0B7A63;

  /* Shape and rhythm */
  --radius-data: 2px;   /* cells, inputs, tags */
  --radius-panel: 6px;  /* panels, dialogs */
  --space-unit: 4px;    /* all spacing is a multiple of this */
}
```

- **Contrast is verified, not assumed:** WCAG AA (4.5:1) for body text, 3:1 for large text and UI
  boundaries. If a pair fails, change the token, not the component. Run axe plus a contrast check.
- **Shadows:** almost none. Separate regions with tone shifts and single rules. A card is used only
  for a discrete object a person acts on as a unit (one tool, one report), never as a wrapper for
  every block of text.
- **Density:** compact 32px rows default for tables; comfortable 40px optional.
- **Colour never carries meaning alone:** pair every status with shape and text.

## 3. Typography — two families, fixed roles

Self-hosted via `@fontsource`, approved 2026-12-24 after package/licence verification:

| Package | Version | Licence | Role |
|---|---|---|---|
| `@fontsource/schibsted-grotesk` | 5.3.1 | OFL-1.1 | UI and prose: navigation, headings, meanings, buttons, reports |
| `@fontsource/spline-sans-mono` | 5.3.1 | OFL-1.1 | Machine layer **only**: raw legacy identifiers, real sample values, SQL, ids |

- Type scale from tokens: 12 / 13 / 14 / 16 / 20 / 28 / 40, deliberate weights and line heights.
- Numbers in tables use `font-variant-numeric: tabular-nums`.
- Sentence case everywhere. No all-caps labels, no tracked-out eyebrows, no accented word in a
  headline, no monospace for decorative small labels.
- Prose line length under 80 characters. Headings are real hierarchy (size + weight), not decoration.

## 4. Motion — action-driven, with one signature moment

Approved level: **signature + subtle craft**. Motion answers a person's action; it is never
decoration. Default duration 120–200ms, ease-out, and `prefers-reduced-motion: reduce` disables
nonessential transitions.

| Kind | Behaviour |
|---|---|
| **Signature moment (Decode approval)** | When a meaning is approved, the raw identifier resolves into its plain-language meaning via a short text transition (cross-fade + width settle, ~180ms). Everything else stays still. |
| **Subtle craft** | Staggered skeleton fill matching real content shape; confidence strip settles to its segment on load; evidence panel takes focus smoothly when a row is selected; input focus ring draws on `--malachite`. |
| **Allowed** | Panel open/close, row expand, toast, upload progress, job-status pulse. |
| **Forbidden** | Scroll-triggered reveals, hover lift on every card, animated gradients, glow, fade-and-slide-up entrances on every section, motion that carries essential meaning when reduced motion is on. |

## 5. Layout concept and shell

- **Left rail:** slim, icon + label, collapsible; keyboard-navigable.
- **Context bar:** current source plus the **true 6-stage pipeline sequence** — 1 Profile,
  2 Meaning, 3 Tools, 4 Policy, 5 Evals, 6 Drift — each with its real state. Numbering is justified
  because this is a genuine sequence.
- **Command palette (`Ctrl/Cmd+K`):** navigation and actions; shortcuts shown in tooltips and menus.
- **Alignment:** asymmetric editorial grid for reading surfaces (Decode, evidence, reports);
  full-bleed dense grids for working surfaces (tables, lineage graph). Never centre everything.
- **Desktop-first expert tool:** fully usable at 1024px; read-only usable with no broken layout at
  390px. Route-level code splitting for heavy screens (lineage, graphs).

```
+----------------------------------------------------------------------------------+
| [rail] | context bar: Source: pagila   1 Profile  2 Meaning  3 Tools  4 Policy... |
|        +-------------------------------------------------------------------------+
|        |                                                                         |
|        |  Page heading (sentence case)                    [primary action]        |
|        |  ---------------------------------------------------------------------  |
|        |  Dense working surface / editorial reading grid                         |
|        |                                                                         |
+----------------------------------------------------------------------------------+
```

## 6. Screen-by-screen direction

| Screen | Direction |
|---|---|
| **6.1 Home** | **Attention queue**, not a stat-card dashboard: what needs a human now (low-confidence columns, paused tools, new drift events), each row with one primary action. Pipeline status lives in the context bar. Empty: "No sources yet. Connect a database or drop a CSV." |
| **6.2 Add data** | One surface: drop zone that also offers "Connect a database". Detected CSV settings (encoding, delimiter, header) as **editable facts with a confidence note**, not a wizard. Chunked upload with real progress and cancel; connection form generated from the backend connector schema; secrets never echoed back ("set" status only). |
| **6.3 Profile** | Table-first and dense: inline distribution sparklines drawn as small SVG (no chart library per cell), null-rate bar, PII flag, relationship suggestions as a list with overlap evidence. Virtualise tables over ~200 rows; server-side sorting/filtering/pagination. |
| **6.4 Review / Decode (hero)** | Two-layer view: **raw layer** (legacy identifier + real sample values, monospace) and **meaning layer** (plain-language meaning, UI face), joined by an **evidence panel** of concrete sample values and join overlaps. Queue ordered by lowest confidence first. Keyboard: `J/K` move, `A` approve, `E` edit, `X` reject, `?` shortcuts. Confidence = segmented strip + number + text label. Approval triggers the signature transition; optimistic update with rollback and audit. |
| **6.5 Tools** | List with status and eval pass state. Detail: typed signature, generated SQL template (monospace), MCP config snippet with copy, version history, and **Try it** console whose form is generated from the tool's input schema. |
| **6.6 Policies** | Role × object matrix with allow/mask/deny encoded as shape + label + colour; "view as `<user>`" permission tester; leak-test results showing the exact probe tried. |
| **6.7 Drift** | Vertical core-sample-style timeline of change detected events; side-by-side schema diff; **affected tools** list from impact analysis with a re-approve flow. |
| **6.8 Lineage** | React Flow canvas, distinct node shape per type (table, column, concept, tool, policy, eval). **Impact mode:** select a changed node, downstream path highlights as blast radius. Legend, filters, keyboard navigation, collapsible groups, progressive reveal for large graphs. |
| **6.9 Reports** | Live preview next to export actions; editorial layout with comfortable measure. |

UI labels follow `Agents.md` §22.8: Semantic map → Data dictionary, Concept → Meaning, Contract →
Data contract, Drift event → Change detected, Tool (`unsafe`) → Paused (data changed).

## 7. States, data, and engineering rules

- **Every data view implements, in order:** loading skeleton shaped like real content → empty
  (invites the named next action) → error (what happened and how to fix it) → success → large data
  (virtualised, server-side paging) → partial/degraded. No blank screens or uncaught rejections.
- **Never hand-write HTTP calls.** Use `src/api/generated/`, regenerated by `make openapi && make client`;
  never edit generated files. `src/lib/apiClient.ts` is a thin wrapper (base URL, auth header,
  error-shape parsing) — no endpoint calls.
- **Server state:** TanStack Query (check installed major version; v5 uses object-style options).
  No server data in global stores. Server data hooks live in `features/<feature>/hooks/`.
- **Forms:** React Hook Form + Zod; validation schemas next to the feature.
- **Routing:** `src/app/router.tsx`, protected routes via `ProtectedRoute`.
- **Styling:** Tailwind + shadcn/ui restyled immediately through §2 tokens; no unthemed defaults.
  Check installed Tailwind major version before writing config (v3 and v4 differ).
- **TypeScript strict:** no `any`, no `@ts-ignore` without explanation and linked issue, no
  non-null assertions to silence errors.
- **Feature folders own their code:** cross-feature imports only via `components/`, `hooks/`, `lib/`,
  `types/`, never into another feature's internals.
- **Security:** no secrets or API keys in frontend code or `VITE_*` variables. Sensitive values
  masked by default, with an explicit audited reveal if the role allows it. Truncate large JSON,
  SQL, or sample values with expand and copy.
- **Accessibility:** semantic HTML, labelled inputs, visible keyboard focus, full keyboard
  operation, `aria-live` for job-status changes, axe clean, contrast verified, reduced motion
  respected.

## 8. Dependencies

Already approved by `unearth-decisions.md` §4 Phase 2 (must be installed and their APIs verified
against installed versions before use): `react`, `react-router`, `@tanstack/react-query`,
`react-hook-form`, `zod`, `tailwindcss`, shadcn/ui, `lucide-react`, `vitest`, `@playwright/test`,
`@axe-core/playwright`, `openapi-typescript`, `openapi-fetch`. Font packages verified 2026-12-24:
`@fontsource/schibsted-grotesk@5.3.1` (OFL-1.1), `@fontsource/spline-sans-mono@5.3.1` (OFL-1.1).

Currently installed: `react`, `react-dom`, `vite`, `typescript`, `oxlint`. Adding any other package
requires approval per `Agents.md` §2.3.

## 9. Build sequence and visual QA

1. Phase 2 (`WORKFLOW.md` §5, tasks 2.1–2.11): tokens in `src/index.css`, generated client,
   app shell (Rail, ContextBar, CommandPalette), `useJobPolling`, Add data + Profile screens;
   remove Vite template leftovers (`src/App.tsx`, `App.css`, unused `assets/`).
2. Phase 3 task 3.14: Decode view with the signature approval transition.
3. For each new screen: screen brief (8 lines) → design plan with ASCII wireframe and §22.2 check →
   human approval → real/seeded data → states → keyboard pass → tests (Vitest + Playwright flow).
4. **Visual QA before reporting:** run against seeded data; capture screenshots at **1440, 1024, and
   390** widths in loading, empty, error, success, and large-data states; actually look at them and
   critique against §22.2 (including the "remove one decorative element" mirror test); check 4px
   alignment, radii by hierarchy, monospace restricted to raw data, no colour-only meaning, tabular
   numbers, prose under 80 chars; keyboard-only pass; axe check with violations fixed (not
   suppressed); contrast check; reduced-motion run. If no browser is available, report
   `NOT RUN: no browser available` and ask the human to review.

## 10. Anti-slop checklist (reject if any applies)

- Warm cream + serif display + terracotta accent; near-black + acid-green/vermilion accent.
- Broadsheet hairline-rule look; identical rounded SaaS cards with soft grey shadows; gradient washes.
- Four identical stat cards across the top; purple/indigo-to-blue gradients, glow, glassmorphism,
  gradient text.
- ALL-CAPS eyebrow labels, middle-dot meta strings (`A · B · C`), `WORD — fragment` labels,
  arrows (`→`) appended to links/buttons, italic/bold/colour-highlighted word in a headline,
  numbered markers on non-sequences.
- Monospace for decorative labels, tinted near-black as "black", emoji icons, stock illustrations,
  lorem ipsum, fake logos/testimonials/metrics, unthemed shadcn/ui defaults, rainbow palettes,
  marketing copy ("Supercharge", "Unlock", "Seamless", "Welcome back").
