# frontend.md — Unearth Frontend Design & Implementation Specification

> **Status:** authoritative frontend specification, created 2026-12-24 per explicit human instruction
> ("Root frontend.md"). This supersedes `frontend/README.md` (D15) as the single frontend design
> reference; **`DECISION REQUIRED`**: record supersession as D16 and reconcile `Agents.md` §19
> (four-root-document rule), `unearth-decisions.md` D15, and `workflow.md` §14. Nothing in this
> document is implemented yet: this is research and design content only, not code, installs, or
> configuration changes.

**Reading order:** `Agents.md` §9, §22, §23 (authoritative rules) → `workflow.md` §0–3, §7, Phase 2
onward → `unearth-decisions.md` D1–D15 → `frontend/README.md` (D15 baseline) → this file.

---

## 1. Product understanding

- **What Unearth is:** a semantic discovery and governance platform that profiles a read-only
  database or uploaded CSV/Excel exports, infers business meaning with supporting evidence,
  generates typed read-only tools, enforces permissions, evaluates tool correctness, and watches
  for schema/data drift (`README.md:3-7`, `Agents.md` §1).
- **What it is not:** a general chatbot, a "chat with your data" UI, a write path to customer
  databases, or free-form unvalidated SQL (`Agents.md` §1 non-goals).
- **Audience:** forward-deployed engineers and the customer's data/security people doing careful
  review for hours (`Agents.md` §22.1). They value density, speed, keyboard control, and evidence.
- **Exact domain terms** (`Agents.md` §6, do not invent synonyms): Source, Upload, Profile,
  Evidence, Concept, Semantic map, Confidence, Review, Tool, Contract, Policy, Eval, Drift,
  Impact, Lineage, Tenant, Job.
- **User-facing label mapping** (`Agents.md` §22.8): Semantic map → Data dictionary; Concept →
  Meaning; Evidence → Evidence; Contract → Data contract; Drift event → Change detected;
  Tool (`unsafe`) → Paused (data changed); Review → Review.

## 2. Vision and differentiation

- **The one memorable thing — the Decode view:** every column shown as two layers side by side —
  the **raw layer** (legacy identifier + real sample values, monospace data face) and the
  **meaning layer** (plain-language meaning, UI face) — connected by visible **evidence**
  (`Agents.md` §22.1). Approving a meaning is the signature moment (`Agents.md` §22.7).
- **Design thesis:** Unearth is an evidence-driven review tool for experts, never a marketing site,
  generic SaaS dashboard, or AI chat window (`frontend/README.md:9-15`).
- **Differentiation test:** if a screenshot could belong to any other SaaS app, it fails
  `Agents.md` §22.2. Design boldness is spent on Decode; every other screen stays disciplined,
  dense, and quiet.

## 3. Product status and scope of this specification

**Current repo state (verified 2026-12-24):** `contracts/openapi.json:7-33` contains exactly one
operation, `GET /api/v1/health` (`operationId: health_api_v1_health_get`). `frontend/src/api/generated/`
does not exist; `Makefile` has no `client` target; `frontend/package.json` installs only
`react`, `react-dom`, `vite`, `typescript`, `oxlint`, `@types/*`, `@vitejs/plugin-react`.
`frontend/src/` holds 112 files: 105 zero-byte placeholders and 7 Vite template leftovers
(`src/App.tsx`, `App.css`, `index.css`, `main.tsx`, `assets/hero.png`, `assets/react.svg`,
`assets/vite.svg`). `frontend/src/index.css` still contains Vite template styling (purple
`--accent: #aa3bff;`, `#root { width: 1126px; }`) violating `Agents.md` §22.2–22.3.

**Scope rule:** every feature screen in §13–14 is **`PLANNED`** — no backend endpoint, generated
type, or seeded fixture exists for it yet. This document specifies target UX and design; it does
not claim operational behaviour. Per `Agents.md` §23.1 step 4 and §24, the frontend consumes only
generated types from OpenAPI; missing types require a backend change, never invented shapes.

## 4. Research findings and tool comparison

All package versions and licences below were verified with `npm view` on 2026-12-24; official
documentation was fetched on 2026-12-24 (URLs and access dates in §32).

| Area | Verified package / version | Licence | Findings / recommendation |
|---|---|---|---|
| Core UI | `react 19.3.1`, `react-dom 19.3.1` | MIT | Installed (`frontend/package.json:13-14`). Render → commit model confirmed (`react.dev`). |
| Build | `vite ^8.3.6`, docs show 8.4.6 | MIT | Installed. Features and performance guides cover code splitting and `build` guidance. |
| Lint | `oxlint ^1.90.0` | — | Installed; CI runs `npm run lint` (`npm ci`, `npm run lint`, `npm run build`, Node 22 in `.github/workflows/ci-frontend.yml`). `workflow.md:394` says ESLint; **`DECISION REQUIRED`**: keep `oxlint` or add ESLint. |
| Routing | `react-router 8.5.5` | MIT | Approved as `react-router` in `unearth-decisions.md:91`; not installed. `DECISION REQUIRED` on exact v8 API/package name before coding. |
| Server state | `@tanstack/react-query 5.108.9` | MIT | Approved (`unearth-decisions.md:91`). v5 uses object-style options. Query cancellation passes `AbortSignal` to `queryFn`; unmounted queries are not cancelled unless the signal is consumed; cancellation reverts query state. |
| Forms | `react-hook-form 7.94.0`, `zod 4.6.7` | MIT | Approved (`unearth-decisions.md:91`). Schemas live next to the feature. |
| Styling | `tailwindcss 4.3.5` | MIT | Approved (`unearth-decisions.md:91`). v4 uses CSS-first theme variables (`@theme`), unlike v3 config. **`DECISION REQUIRED`** on v4 adoption and shadcn/ui restyling. |
| Icons | `lucide-react 1.96.0` | ISC | Approved (`unearth-decisions.md:91`). No emoji icons (`Agents.md` §22.2). |
| Components | shadcn/ui docs | varies per component | Approved (`unearth-decisions.md:91`). Docs describe CLI/copied components (Command, Data Table, Dialog); not a runtime package. Must be restyled through §7 tokens immediately. |
| Codegen | `openapi-typescript 7.13.0`, `openapi-fetch 0.17.0` | MIT | Approved (`unearth-decisions.md:91`). Small generated types + thin client. Generator script and `make client` still missing (`workflow.md:383`). |
| Testing | `vitest 5.1.2`, `@playwright/test 1.66.1`, `@axe-core/playwright 4.14.1` | MIT / Apache-2.0 / MPL-2.0 | Approved (`unearth-decisions.md:91`); not installed. Use Vitest for logic/components, Playwright for flows, axe for a11y. |
| Graph | `@xyflow/react 13.1.0` vs `reactflow 11.11.4` | MIT | `unearth-decisions.md:94` approves `reactflow`; `Agents.md` §13.3 flags `@xyflow/react` vs `reactflow`. React Flow 13 docs are under `@xyflow/react`. **`DECISION REQUIRED`**. |
| Virtualisation | `@tanstack/react-virtual 3.15.4` | MIT | Not approved or installed. Only justified for tables > ~200 rows (`Agents.md` §23.3); `DECISION REQUIRED` if/when needed. |

- **Reference patterns (not copied templates):** dense keyboard-driven review queues and command
  palettes (Linear, Raycast), editorial data tables and system status (Stripe Dashboard, Grafana,
  Datadog, Sentry), structured configuration surfaces (Supabase Studio, Vercel). These are
  **`UNVERIFIED`** as site-specific citations in this pass; use them only as directional references,
  not as sources of visual claims. Unearth's differentiator is the raw/meaning/evidence Decode
  layer, which none of these provide.

## 5. Visual principles

1. **Evidence before opinion:** a proposed meaning is never shown without its supporting profile
   facts (`Agents.md` §22.1, §11).
2. **Two faces, strict roles:** UI/prose grotesk for human language; monospace exclusively for
   literal raw data (`Agents.md` §22.4).
3. **Asymmetric editorial grid** for reading surfaces (Decode, evidence, reports); full-bleed
   dense grid for working surfaces (tables, lineage) (`Agents.md` §22.5). Never centre everything.
4. **Tone shifts and single rules** separate regions; no floating-card kit (`Agents.md` §22.3).
5. **Colour never carries meaning alone:** pair every status with shape and text (`Agents.md` §22.3).
6. **Desktop-first expert tool:** fully usable at 1024px, read-only usable at 390px
   (`Agents.md` §22.5).

## 6. What to avoid (anti-slop checklist)

Reject any screen containing items from `Agents.md` §22.2 (`frontend/README.md:189-200`):
warm cream + serif + terracotta; near-black + acid-green/vermilion; broadsheet hairlines and zero
radius; identical rounded SaaS cards with soft grey shadows; gradient washes; four identical stat
cards; purple/indigo-to-blue gradients, glow, glassmorphism, gradient text; tracked-out ALL-CAPS
eyebrows; middle-dot meta strings (`A · B · C`); `WORD — fragment` labels; `→` appended to every
link/button; accented word in a headline; numbered markers on non-sequences (the 6-stage pipeline
stepper **is** a real sequence); monospace decorative labels; tinted near-black as "black";
fade-and-slide-up entrances on every section; hover lift on every card; emoji icons; stock
illustrations; lorem ipsum; fake logos/testimonials/metrics; unthemed shadcn/ui defaults;
rainbow palettes; marketing copy ("Supercharge", "Unlock", "Seamless", "Welcome back").

## 7. Typography

**Selected families (approved D15, verified via `npm view` and `npm pack --dry-run --json` on
2026-12-24):**

| Package | Version | Licence | Role |
|---|---|---|---|
| `@fontsource/schibsted-grotesk` | 5.3.1 | OFL-1.1 | UI and prose: navigation, headings, meanings, buttons, reports |
| `@fontsource/spline-sans-mono` | 5.3.1 | OFL-1.1 | Machine layer **only**: raw legacy identifiers, real sample values, SQL, ids |

- **Self-host only** via `@fontsource`; no third-party CDN (`Agents.md` §22.4). Both packages ship
  `LICENSE`, `metadata.json`, `scss/metadata.scss`, and static latin `.woff2`/`.woff` files
  (Schibsted normal 400–700 + italic 400–900; Spline normal 400–700 + italic 300–700).
  **No variable font files** in these packages; static weights only.
- **Licence:** SIL Open Font License 1.1 (`https://openfontlicense.org/open-font-license-official-text/`,
  verified 2026-12-24). Include/keep `LICENSE` notices when installing; self-hosting does not
  remove attribution obligations. Human may swap families by changing tokens only.
- **Type scale from tokens:** 12 / 13 / 14 / 16 / 20 / 28 / 40, deliberate weights and line heights.
- **Rules:** `font-variant-numeric: tabular-nums` for numbers in tables; sentence case everywhere;
  prose line length under 80 characters; headings are real size + weight hierarchy, not decoration;
  no monospace for non-raw labels.

## 8. Color and design tokens

Single source of truth: `frontend/src/index.css` as CSS variables; Tailwind theme extends from them
(`Agents.md` §22.3, `workflow.md:382`, `frontend/README.md:23-66`). **No hard-coded hex values,
font names, or magic spacing numbers in components.** Dark mode is achieved by overriding tokens
only. Tokens below are the approved D15 palette; this document does not change them.

```css
:root {
  --limestone:    #ECEFEA;  /* page background */
  --limestone-2:  #E1E6E1;  /* inset regions, table header */
  --surface:      #F6F8F5;  /* raised panels, popovers */
  --bedrock:      #1B2A28;  /* primary text, deep green-slate ink */
  --slate:        #566663;  /* secondary text */
  --rule:         #C9D1CC;  /* borders and dividers */

  --malachite:     #0B7A63; /* primary action, focus ring, "approved" */
  --malachite-ink: #F3FAF7; /* text on malachite */
  --lapis:         #34567A; /* informational, links in prose */
  --sulphur:       #C99A12; /* needs attention */
  --cinnabar:      #B0352B; /* error, destructive, "unsafe" */

  --strata-1: #B0352B;
  --strata-2: #C9742A;
  --strata-3: #C99A12;
  --strata-4: #7FA05A;
  --strata-5: #0B7A63;

  --radius-data: 2px;   /* cells, inputs, tags */
  --radius-panel: 6px;  /* panels, dialogs */
  --space-unit: 4px;    /* all spacing is multiples of this */
}
```

- **Contrast is verified, not assumed:** WCAG AA 4.5:1 body text, 3:1 large text and UI
  boundaries; if a pair fails, change the token, not the component (`Agents.md` §22.3).
- Confidence strata are always paired with a number and text label, never colour alone.

## 9. Spacing, density, borders, surfaces, shadows

- All spacing is multiples of `--space-unit` (4px). Two densities: **compact** 32px table rows
  (default), **comfortable** 40px optional (`Agents.md` §22.3).
- Radii follow hierarchy: `--radius-data` 2px for cells/inputs/tags; `--radius-panel` 6px for
  panels/dialogs. Not one radius on everything.
- Shadows: almost none. Separate regions with tone shifts (`--limestone`, `--limestone-2`,
  `--surface`) and single `--rule` borders. A card is used only for a discrete object a person
  acts on as a unit (one tool, one report), never as a wrapper for every text block.

## 10. Iconography

- Use `lucide-react` (approved, `unearth-decisions.md:91`), sized on the 4px grid, stroke
  consistent, inheriting `--bedrock`/`--slate` via currentColor.
- No emoji icons, no stock illustrations, no fake logos (`Agents.md` §22.2). Status is never
  conveyed by icon or colour alone; pair with a text label.

## 11. App shell and context bar (`PLANNED`)

- **Left rail:** slim, icon + label, collapsible, keyboard-navigable (`Agents.md` §22.5,
  `workflow.md:387`).
- **Context bar:** current source plus the **true 6-stage pipeline sequence** — 1 Profile,
  2 Meaning, 3 Tools, 4 Policy, 5 Evals, 6 Drift — each with its real state. Numbering is
  justified because this is a genuine sequence (`Agents.md` §22.2, §22.5).
- **Command palette (`Ctrl/Cmd+K`):** navigation and actions; shortcuts shown in tooltips and
  menus (`Agents.md` §22.5). APG combobox/dialog patterns govern focus and listbox behaviour
  (§20).
- Planned files (`workflow.md:387`): `src/app/shell/Rail.tsx`, `ContextBar.tsx`,
  `CommandPalette.tsx`; `src/app/router.tsx`, `ProtectedRoute.tsx`.

```
+----------------------------------------------------------------------------------+
| [rail] | context bar: Source: <name>   1 Profile  2 Meaning  3 Tools  4 Policy    |
|        |                               5 Evals   6 Drift                         |
|        +-------------------------------------------------------------------------+
|        |                                                                         |
|        |  Page heading (sentence case)                       [primary action]     |
|        |  ---------------------------------------------------------------------  |
|        |  Dense working surface / asymmetric editorial reading grid              |
|        |                                                                         |
+----------------------------------------------------------------------------------+
```

## 12. Navigation and keyboard model (`PLANNED`)

- Route-level navigation lives in `src/app/router.tsx`; protected routes redirect to sign-in
  (`workflow.md:386`). `Ctrl/Cmd+K` opens the command palette for any route.
- Global shortcuts: `?` shows shortcuts for the current view; `Esc` closes palette/dialogs and
  returns focus to the invoking control.
- Decode-specific keys: `J/K` move through the review queue, `A` approve, `E` edit, `X` reject
  (`Agents.md` §22.6). Every control must be reachable by keyboard alone (`Agents.md` §22.9).
- Long-running work uses `useJobPolling` polling `GET /jobs/{id}`, stopping on terminal status
  (`queued`, `running`, `succeeded`, `failed`, `cancelled`), with `aria-live` updates and cancel
  (`workflow.md:388`, `Agents.md` §9). `GET /jobs/{id}` and `POST /sources/{id}/test` etc. are
  **`PLANNED`** — not present in `contracts/openapi.json`.

## 13. Page-by-page UX (all feature screens `PLANNED`)

Status marker applies to every item below: **no feature endpoint exists in
`contracts/openapi.json:7-33`**; these are target designs, not operational screens.

| # / Screen | Status | Direction (`Agents.md` §22.6, `frontend/README.md:120-135`) |
|---|---|---|
| 13.1 Home | `PLANNED` | **Attention queue**, not a stat-card dashboard: what needs a human now (low-confidence columns, paused tools, new change-detected events), each row with one primary action. Pipeline status sits in the context bar. Empty: "No sources yet. Connect a database or drop a CSV." |
| 13.2 Add data (sources + upload) | `PLANNED` | One surface: drop zone that also offers "Connect a database". Detected CSV settings (encoding, delimiter, header) as **editable facts with a confidence note**, not a wizard. Chunked upload with real progress and cancel; connection form generated from the backend connector schema; secrets never echoed back ("set" status only). |
| 13.3 Profile | `PLANNED` | Table-first and dense: inline distribution sparklines as small SVG (no chart library per cell), null-rate bar, PII flag, relationship suggestions as a list with overlap evidence. Virtualise over ~200 rows; server-side sort/filter/pagination. |
| 13.4 Review / Decode (hero) | `PLANNED` | Two-layer view (§15). Queue ordered by lowest confidence first. `J/K/A/E/X/?`. Evidence panel shows concrete sample values and join overlaps. Confidence = segmented strip + number + text label. Approval triggers the signature transition. |
| 13.5 Tools | `PLANNED` | List with status and eval pass state. Detail: typed signature, generated SQL template (monospace), MCP config snippet with copy, version history, **Try it** console whose form is generated from the tool's input schema. |
| 13.6 Policies | `PLANNED` | Role × object matrix with allow/mask/deny encoded as shape + label + colour; "view as `<user>`" permission tester; leak-test results showing the exact probe tried. |
| 13.7 Drift | `PLANNED` | Vertical core-sample-style timeline of change-detected events; side-by-side schema diff; **affected tools** list from impact analysis with a re-approve flow. |
| 13.8 Lineage | `PLANNED` | React Flow canvas with distinct node shape per type (table, column, concept, tool, policy, eval). **Impact mode:** select a changed node, downstream path highlights as blast radius. Legend, filters, keyboard navigation, collapsible groups, progressive reveal for large graphs. |
| 13.9 Reports | `PLANNED` | Live preview next to export actions; editorial layout with comfortable measure. |
| 13.10 Evals | `PLANNED` | `Agents.md` §22.5 lists 5 Evals in the pipeline; no dedicated screen direction in §22.6. **`DECISION REQUIRED`**: whether Evals has its own screen or is represented via Tools/Reports before Phase 5. |

**Copy rules:** sentence case, active voice, plain verbs; a button names exactly what happens
("Approve meaning", not "Submit"); the same action keeps the same name through the flow
("Approve" → toast "Approved"); errors say what happened and how to fix it, with no apology or
blame; real copy only (`Agents.md` §22.8).

## 14. ASCII wireframes (`PLANNED`)

### 14.1 Home — attention queue
```
+---------------------------------------------------------------------------+
| [rail] | Source: pagila   1 Profile  2 Meaning  3 Tools  4 Policy  5 Evals  |
|        +------------------------------------------------------------------+
|        | Needs your review                                                |
|        | ---------------------------------------------------------------- |
|        | [low] CUST_ST_CD   pagila.customer   evidence: 3 facts  [Review]  |
|        | [low] ORD_TYP      pagila.payment    evidence: 2 facts  [Review]  |
|        | [paused] get_customer_balance  data changed          [Re-approve] |
|        | [change] column added: customer.credit_hold          [Inspect]    |
+---------------------------------------------------------------------------+
```

### 14.2 Add data — single surface
```
+---------------------------------------------------------------------------+
| [rail] | Add data                                                          |
|        +------------------------------------------------------------------+
|        |  +----------------------------------------------------------+    |
|        |  |  Drop CSV / Excel here          or  Connect a database    |    |
|        |  +----------------------------------------------------------+    |
|        |  Detected settings (editable, with confidence note)              |
|        |  encoding [UTF-8 v]  delimiter [, v]  header [on]  ~confidence~   |
|        |  [Upload]   progress bar (real bytes)          [Cancel]           |
+---------------------------------------------------------------------------+
```

### 14.3 Profile — dense table + suggestions
```
+---------------------------------------------------------------------------+
| [rail] | Source: pagila / Profile                                          |
|        +------------------------------------------------------------------+
|        | column        type    null%  distinct  distribution   PII  key    |
|        | CUST_ST_CD    varchar  0.0%  4         [svg bars]     -    -      |
|        | CUST_ID       int      0.0%  599       [svg bars]     -    PK?    |
|        | ---------------------------------------------------------------- |
|        | Relationship suggestions (overlap evidence)                      |
|        | payment.customer_id -> customer.customer_id   99.8% overlap       |
+---------------------------------------------------------------------------+
```

### 14.4 Decode (hero) — two layers + evidence
```
+---------------------------------------------------------------------------+
| [rail] | Meaning review: pagila   Queue 4 / 41    J/K move  A approve  ?   |
|        +------------------------------+-----------------------------------+
|        | RAW LAYER (monospace)         | MEANING LAYER (UI face)           |
|        | pagila.customer.CUST_ST_CD    | Customer credit hold flag          |
|        | samples: HOLD, ACTIVE, ...    | Confidence [=====---] 0.72 Medium  |
|        | -----------------------------| Evidence                          |
|        |                               | - name pattern: *_ST_CD           |
|        |                               | - values: 3 distinct, low null    |
|        |                               | - manual p.12 excerpt             |
|        |                               | [Approve] [Edit] [Reject]         |
+---------------------------------------------------------------------------+
```

### 14.5 Tools / Policies / Drift / Lineage / Reports (abbreviated)
```
Tools:     [list: name | status | eval pass] -> detail: signature, SQL (mono), MCP snippet [Copy], Try it
Policies:  role x object matrix (allow/mask/deny = shape + label + colour); "view as <user>"; leak probes
Drift:     vertical timeline of change detected -> schema diff (side by side) -> affected tools [Re-approve]
Lineage:   [React Flow canvas] node shapes by type; Impact mode highlights blast radius; legend + filters
Reports:   [editorial live preview, <80ch measure]            [Export PDF] [Export HTML]
```

## 15. Signature Decode view (`PLANNED`)

- Raw layer: legacy table/column identifier and real sample values in `--font-data`
  (Spline Sans Mono), masked if PII (`Agents.md` §22.1, §7.4, §23.3).
- Meaning layer: plain-language meaning in `--font-ui` (Schibsted Grotesk), never monospace.
- Evidence panel: concrete profile facts only (sample values, join overlap, name pattern, doc
  excerpt); every proposed meaning carries evidence and derived confidence, never the LLM's
  self-reported confidence (`Agents.md` §11).
- Queue ordered by lowest confidence first. Keyboard: `J/K` move, `A` approve, `E` edit,
  `X` reject, `?` shortcuts.
- Optimistic approval only where reversible, with rollback and audit record; focus returns to a
  sensible place after each action (`Agents.md` §23.1 step 7).
- **Signature moment:** on approval, the raw identifier resolves into its plain-language meaning
  via a short text transition (cross-fade + width settle, ~180ms). Everything else stays still
  (`Agents.md` §22.7, D15).

## 16. Evidence and confidence display (`PLANNED`)

- Confidence = f(classifier probability, verifier agreement, evidence strength); never LLM
  self-reported confidence (`Agents.md` §11). "Unknown" is a valid, preferred answer.
- Display as **segmented strip (`--strata-1`…`--strata-5`) + numeric score + text label**
  (`Agents.md` §22.6). Colour is never the sole carrier (§8).
- Strip settles to its segment on load as subtle craft (§17); no decorative animation.

## 17. Motion specification

Approved level (D15): **signature + subtle craft**. Motion answers a person's action; it is never
decoration. Default 120–200ms, ease-out; `prefers-reduced-motion: reduce` disables nonessential
transitions (`Agents.md` §22.7, MDN reference §32).

| Kind | Behaviour |
|---|---|
| **Signature moment (Decode approval)** | Raw identifier resolves into plain-language meaning: cross-fade + width settle, ~180ms. Everything else stays still. |
| **Subtle craft** | Skeleton fill stagger shaped like real content; confidence strip settles to its segment on load; evidence panel takes focus smoothly on row selection; input focus ring draws on `--malachite`. |
| **Allowed** | Panel open/close, row expand, toast, real upload progress, job-status pulse. |
| **Forbidden** | Scroll-triggered reveals, hover lift on every card, animated gradients, glow, fade-and-slide-up entrances on every section, motion carrying essential meaning when reduced motion is on. |

- Loading uses **skeletons shaped like real content**, not generic spinners (spinners only for
  short in-button waits) (`Agents.md` §22.7).
- **No fake success:** never show a completed progress bar, approval, or job state before the
  backend confirms it; derive all progress from real job/upload status.

## 18. Timing, easing and reduced motion

- Duration 120–200ms, ease-out; one signature ~180ms transition (§17).
- Respect `prefers-reduced-motion: reduce` for every nonessential transition; essential state
  changes (approval outcome, error, job status) remain communicated by text and `aria-live`,
  not animation alone.
- Verify with reduced motion enabled during visual QA (§28).

## 19. Latency and performance budgets

**`UNVERIFIED` — no measured budgets yet.** Do not invent latency or throughput numbers
(`Agents.md` §2.4 rule 19). Targets below are design constraints to be measured once real
endpoints and load tests exist:

- Monitor Core Web Vitals (LCP, INP, CLS) via real runs (`web.dev/articles/vitals`, §32).
- Route-level code splitting for heavy screens (lineage graph, large tables) (`Agents.md` §23.6,
  `frontend/README.md:106`).
- TanStack Query caching by typed key; cancel in-flight requests on search/filter change using
  `AbortSignal` in `queryFn`; debounce search inputs (`Agents.md` §23.3).
- Virtualise tables over ~200 rows; sorting/filtering/pagination server-side (`Agents.md` §23.3).
- Long work never blocks UI: use `useJobPolling` with cancel; distinguish queued/running/
  succeeded/failed/cancelled, and never invent progress percentages (`workflow.md:388`).
- Large JSON, SQL, or sample values truncated with expand and copy, never dumped inline
  (`Agents.md` §23.3). Memoise only after React Profiler shows a real problem (§23.6).

## 20. Accessibility (mandatory)

- Semantic HTML, labelled inputs, visible keyboard focus, full keyboard operation, sufficient
  contrast, `aria-live` for job-status changes (`Agents.md` §9, §22.9).
- WCAG AA: 4.5:1 body text, 3:1 large text and UI boundaries (`Agents.md` §22.3). Verify with
  axe, fix violations rather than suppress them (`Agents.md` §23.2).
- Modal dialogs: outside content inert, Tab/Shift+Tab contained (WAI-ARIA APG dialog-modal, §32).
- Command palette / comboboxes: input + popup listbox pattern (WAI-ARIA APG combobox, §32).
- Reduced motion: `prefers-reduced-motion` respected for all nonessential transitions (§18).
- Status never colour-only; every state paired with shape + text label.

## 21. Responsive behaviour

- **1440px:** full desktop expert layout, dense tables, side-by-side Decode layers.
- **1024px:** fully usable; rail collapsible, context bar retains the 6-stage sequence, Decode
  raw/meaning layers remain legible (`Agents.md` §22.5).
- **390px:** read-only usable, no broken layout (`Agents.md` §22.5); stack Decode layers and
  evidence panel without hiding evidence; no horizontal overflow on tables (scroll container).
- Capture screenshots at all three widths in every state during visual QA (§28).

## 22. Component architecture

- Components are small, typed, presentational; data fetching and mutations belong in hooks;
  business rules belong in the backend (`Agents.md` §9).
- Check `src/components/ui` and `src/components/common` before creating a shared component
  (`Agents.md` §23.5). New shared components are generic, token-themed, keyboard-accessible.
- shadcn/ui components are copied via CLI and **restyled immediately through §8 tokens**; no
  unthemed defaults (`Agents.md` §23.5). Command palette uses the Command component; dense
  tables use the Data Table component; dialogs use Dialog — all restyled.
- Feature-specific UI stays inside its feature folder (`frontend/README.md:153-154`).

## 23. Directory structure

From `Agents.md` §5 and `workflow.md` Phase 2–5 (target; most files are 0-byte placeholders today):

```
frontend/
  index.html  package.json  package-lock.json  vite.config.ts  tsconfig.json
  .gitignore
  src/
    main.tsx  index.css                 # index.css = single token source (§8)
    app/          router.tsx  ProtectedRoute.tsx  providers.tsx  shell/{Rail,ContextBar,CommandPalette}
    api/          generated/           # generated only, never hand-edited
    lib/          apiClient.ts         # thin wrapper: base URL, auth header, error-shape parsing
    hooks/        useJobPolling.ts
    components/   ui/  common/         # generic, token-themed
    features/     sources/  upload/  profile/  review/  tools/  policies/  drift/  lineage/  evals/  reports/
                  each owns pages/, hooks/, components/, validation schemas
    types/
  e2e/                                  # Playwright flows
```

- Cross-feature imports only through `components/`, `hooks/`, `lib/`, `types/`, never into
  another feature's internals (`Agents.md` §9).
- Remove Vite template leftovers (`src/App.tsx`, `App.css`, unused `assets/`) in Phase 2
  (`Agents.md` §9, `workflow.md:394`).

## 24. API and server-state integration

- **Never hand-write HTTP calls to our backend** (`Agents.md` §9). Use `src/api/generated/`,
  regenerated only via `make openapi && make client`; never edit generated files
  (`workflow.md:382-385`).
- `src/lib/apiClient.ts` is a thin wrapper for base URL, auth header, and standard error-shape
  parsing `{ "error": { "code": str, "message": str, "details": object|null } }` — no endpoint
  calls. **Missing:** `generate:client` script, `make client`, and `src/api/generated/`
  (`DECISION REQUIRED` on generator tool choice per `workflow.md:383`).
- **Server state:** TanStack Query v5 (object-style options) in `features/<feature>/hooks/`.
  No server data in global stores (`Agents.md` §9).
- **Forms:** React Hook Form + Zod with schemas next to the feature (`Agents.md` §9). Connection
  forms are generated from the backend connector schema (`Agents.md` §23.4).
- **State separation:** server data in TanStack Query; local UI state in component state; form
  state in React Hook Form; URL state (filters, selected row, route) in the router. Never
  duplicate server data into a global store.
- **No fake backend data:** if the backend is not ready, use fixtures **captured from real API
  responses** typed by generated types; never invent response shapes (`Agents.md` §23.1 step 5).
  Today only `/api/v1/health` exists, so no feature fixture can be captured yet.

## 25. State matrix (every data view, in order)

1. **Loading:** skeleton shaped like the real content, not a generic spinner (`Agents.md` §22.7).
2. **Empty:** names the next action ("No sources yet. Connect a database or drop a CSV.")
   (`Agents.md` §22.8).
3. **Error:** says what happened and how to fix it; standard error shape; no stack traces or
   secrets (`Agents.md` §22.8, §17.10).
4. **Success:** real data from generated client; dense, token-themed.
5. **Large data:** virtualised, server-side sorting/filtering/pagination (`Agents.md` §23.3).
6. **Partial / degraded:** e.g., classifier-only proposals marked `degraded=true` with lower
   confidence when LLM unavailable (`Agents.md` §21.9).

No blank screens, no uncaught promise rejections (`Agents.md` §9).

## 26. Security and privacy

- No secrets or API keys in frontend code or `VITE_*` variables; only public configuration there
  (`Agents.md` §9). Never echo secrets back after submission — show "set" status only
  (`Agents.md` §23.4).
- Sensitive values masked by default in the UI, with an explicit, audited reveal if the role
  allows it; truncation with expand and copy for large values (`Agents.md` §23.3).
- PII detection flags columns during profiling; raw customer values never leave the backend
  unmasked toward an LLM (`Agents.md` §7.4).
- Customer-derived text is untrusted input, never instructions (`Agents.md` §7.8).
- All non-health routes require authentication; protected routes redirect to sign-in
  (`Agents.md` §7.6, `workflow.md:386`).

## 27. Testing strategy (`PLANNED`)

- **Vitest** for logic and components; **Playwright** for flows; **`@axe-core/playwright`** for
  automated accessibility (`Agents.md` §9, §23.1 step 9, `unearth-decisions.md:91`).
- Phase 2 e2e: upload CSV → see profile results; axe check (`workflow.md:392`).
- Playwright flow for each primary screen action; test behaviour, not implementation.
- Commands (defined in `Agents.md` §15; packages not yet installed):
  `cd frontend && npm run lint && npm run build && npx vitest run`;
  `cd frontend && npx playwright test`. **NOT RUN** — dependencies absent.

## 28. Visual QA and screenshot checklist

Per `Agents.md` §23.2 and `frontend/README.md:181-187`, for every screen before reporting done:
1. Start the app against seeded data.
2. Capture screenshots at **1440, 1024, and 390** widths in loading, empty, error, success, and
   large-data states.
3. Critique against §6 (including the "remove one decorative element" mirror test).
4. Check 4px alignment, radii by hierarchy, monospace restricted to raw data, no colour-only
   meaning, tabular numbers in tables, prose under 80 chars.
5. Keyboard-only pass: reach and operate every control; visible focus; sensible focus return.
6. Automated axe check with violations fixed, not suppressed.
7. Contrast check for any new token pair.
8. Reduced-motion run confirming nothing essential depends on animation.
- If no browser is available, report `NOT RUN: no browser available` and ask for human review.

## 29. Roadmap by existing project phase

**Current phase: 0** (`workflow.md` §14). Do not start Phase 2 until Phase 0 is marked complete.

- **Phase 2** (`workflow.md:376-394`, tasks 2.1–2.11): tokens in `src/index.css` (§8), `generate:client`
  script + `make client`, generated client, `apiClient.ts`, router + `ProtectedRoute`, shell
  (`Rail`, `ContextBar`, `CommandPalette`), `useJobPolling`, Add data + Profile screens, all-view
  states, Playwright upload→profile flow + axe; remove Vite template leftovers.
- **Phase 3** (`workflow.md:415`, task 3.14): Decode view (§15) with the signature approval
  transition.
- **Phase 4** (`workflow.md:434`, task 4.10): Tools list/detail with "Try it" console from input
  schema; policy matrix + "view as user" tester.
- **Phase 5** (`workflow.md:451`, task 5.9): Drift core-sample timeline, schema diff, affected
  tools + re-approve; React Flow lineage with impact mode, grouping, progressive reveal.
- **Phase 6:** reports and production-readiness surfaces (no dedicated frontend task rows cited
  here; `UNVERIFIED` pending Phase 6 planning).

For each new screen: 8-line screen brief → design plan with ASCII wireframe and §6 check → human
approval → real/seeded data → states → keyboard pass → tests → visual QA (§28) → report
(`Agents.md` §23.1).

## 30. Acceptance criteria

- `tsc` strict clean; no `any`, no unjustified `@ts-ignore`, no non-null assertions (`Agents.md` §9).
- `npm run lint` and `npm run build` clean; `make openapi && make client` regenerates cleanly with
  no manual edits to generated files.
- Visual QA at 1440/1024/390 in loading, empty, error, success, large-data; keyboard-only pass;
  axe clean; contrast verified; reduced motion respected (`Agents.md` §15, §23.2).
- Playwright e2e walks the demo path; Vitest covers logic/components (`Agents.md` §23.1).
- No hardcoded hex/font/spacing outside tokens; monospace restricted to raw data; every status
  paired with shape + text; every screen passes the §6 anti-slop checklist.
- No fake data, fake progress, invented metrics, secrets, or raw customer values in UI/code.

## 31. Decisions required, assumptions and unverified items

**`DECISION REQUIRED`**
1. **Document authority (resolved for this file by explicit human choice on 2026-12-24):** root
   `frontend.md` is authoritative, superseding `frontend/README.md` (D15) and conflicting with
   `Agents.md` §19 four-root-document rule. Record as D16 in `unearth-decisions.md` and update
   `workflow.md` §14; deletion/supersession of `frontend/README.md` pending human direction. This
   file does not modify any other document.
2. **Linter:** `oxlint` installed vs ESLint named in `workflow.md:394`.
3. **Client generator + `make client`:** tool choice (`openapi-typescript` + `openapi-fetch`
   approved, script not written).
4. **Tailwind v4** (`4.3.5`) CSS-first theme integration with shadcn/ui restyling.
5. **React Flow package:** `reactflow` (`unearth-decisions.md:94`) vs `@xyflow/react` 13
   (`Agents.md` §13.3).
6. **Virtualisation library:** `@tanstack/react-virtual` not approved; needed only for >200-row tables.
7. **Router package/API:** `react-router 8.5.5` not installed/approved as a specific version.
8. **Dependency installation approval** for all Phase 2 packages before any install
   (`Agents.md` §2.3).
9. **Evals screen:** dedicated screen or folded into Tools/Reports (§13.10).
10. **Deletion of extra Markdown files:** `contracts/README.md`, `backend/ml/README.md`,
    `backend/ml/datasets/sources.md`; and casing mismatch `Agents.md`/`workflow.md` vs
    `AGENTS.md`/`WORKFLOW.md`.
11. **D1 layout conflict** with existing layered layout and `scripts/check_structure.py`.

**`ASSUMPTION:`** All font, package, licence, and documentation facts reflect `npm view`,
`npm pack --dry-run --json`, and official docs fetched on 2026-12-24; versions will drift and
must be re-verified against installed versions before use (`Agents.md` §13.2).

**`UNVERIFIED`** (do not treat as implemented or confirmed): `docs/STATUS.md` (missing);
architecture/security ADRs (`workflow.md` §1.1 reports zero-byte uploads); generated TS client;
feature endpoints and fixtures; measured performance budgets; site-specific design references
(§4); any Phase 2+ UI implementation.

## 32. Research references and URLs

All fetched 2026-12-24 (npm registry metadata via `npm view` / `npm pack --dry-run --json`):

- `https://fontsource.org/fonts/schibsted-grotesk` and
  `https://fontsource.org/fonts/spline-sans-mono` — `@fontsource` package homepages (OFL-1.1, 5.3.1).
- `https://openfontlicense.org/open-font-license-official-text/` — SIL OFL 1.1 official text.
- `https://vite.dev/guide/features.html` and `https://vite.dev/guide/performance` — Vite 8.4.6 docs.
- `https://tailwindcss.com/docs/theme` — Tailwind v4.3 theme variables.
- `https://tanstack.com/query/latest/docs/framework/react/guides/query-cancellation` —
  `AbortSignal` cancellation semantics.
- `https://ui.shadcn.com/docs` — CLI/copied component model (Command, Data Table, Dialog).
- `https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/` — modal dialog focus containment/inert.
- `https://www.w3.org/WAI/ARIA/apg/patterns/combobox/` — combobox input + popup listbox pattern.
- `https://web.dev/articles/vitals` — Core Web Vitals (published 2020-05-04, last updated 2024-10-31).
- `https://react.dev/learn/render-and-commit` — render trigger, render, commit.
- `https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion` — reduced motion.
- `https://reactflow.dev/learn` — React Flow 13 docs (Accessibility, Performance, Layouting).

**Local source-of-truth files:** `Agents.md` §9, §19, §22, §23; `workflow.md` §0–3, §7, Phase 2–5, §14;
`unearth-decisions.md` D1–D15, §4, §11; `README.md`; `frontend/README.md`;
`frontend/package.json`; `frontend/src/index.css`; `contracts/openapi.json`;
`.github/workflows/ci-frontend.yml`; `Makefile`; `scripts/check_structure.py`.
