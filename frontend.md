# frontend.md — Unearth Frontend Design & Implementation Specification

> **Status:** authoritative frontend specification (D34/D35, D36 accepted), revised 2026-12-28
> with the constellation-on-black visual system. D36 is the single source of truth for the
> application frontend. D37 applies only to the MkDocs site in `docsite/`.

**Reading order:** `AGENTS.md` §9, §22, §23 → `WORKFLOW.md` §0–3, §7, Phase 2 onward →
`unearth-decisions.md` → this file.

---

## 0. Decision status (D36 accepted)

**D36 is Accepted** (`unearth-decisions.md` D36, 2026-12-27). `frontend.md` replaces D15's palette
and fonts and overrides the visual rules in `AGENTS.md` §22, which now points here.

- Public pages (`/`, `/login`) may ship the 3D/ambient particle scene with a static poster fallback
  when WebGPU is unavailable or `prefers-reduced-motion` is set.
- Workbench routes (`/app/*`) render **no particles by default**; a lazy-loaded, off-by-default
  ambient-motion toggle is available in the shell so particles never block table readability or
  Phase 2 delivery. Gradients remain confined to the particle scene and logo.
- `@fontsource/inter` is the public-safe fallback for `PPNeueMontreal` (no unlicensed commercial
  font files are committed); `@fontsource/spline-sans-mono` is used strictly for raw identifiers,
  SQL, and sample values.
- `AGENTS.md` §22 usability, copy, and accessibility rules continue to apply unchanged; D37 is
  scoped exclusively to `docsite/`.

---

## 1. Product understanding

- **What Unearth is:** a semantic discovery and governance platform that profiles a read-only
  database or uploaded CSV/Excel exports, infers business meaning with supporting evidence,
  generates typed read-only tools, enforces permissions, evaluates tool correctness, and watches
  for schema/data drift (`README.md:3-7`, `AGENTS.md` §1).
- **What it is not:** a general chatbot, a "chat with your data" UI, a write path to customer
  databases, or free-form unvalidated SQL (`AGENTS.md` §1 non-goals).
- **Audience:** forward-deployed engineers and the customer's data/security people doing careful
  review for hours (`AGENTS.md` §22.1). They value density, speed, keyboard control, and evidence.
- **Exact domain terms** (`AGENTS.md` §6, do not invent synonyms): Source, Upload, Profile,
  Evidence, Concept, Semantic map, Confidence, Review, Tool, Contract, Policy, Eval, Drift,
  Impact, Lineage, Tenant, Job.
- **User-facing label mapping** (`AGENTS.md` §22.8): Semantic map → Data dictionary; Concept →
  Meaning; Evidence → Evidence; Contract → Data contract; Drift event → Change detected;
  Tool (`unsafe`) → Paused (data changed); Review → Review.

---

## 2. Vision and differentiation

- **The one memorable thing — the Decode view:** every column shown as two layers side by side —
  the **raw layer** (legacy identifier + real sample values, monospace data face) and the
  **meaning layer** (plain-language meaning, UI face) — connected by visible **evidence**
  (`AGENTS.md` §22.1). Approving a meaning is the signature moment (`AGENTS.md` §22.7).
- **Design thesis:** Unearth is an evidence-driven review tool for experts, never a
  generic SaaS dashboard, or AI chat window (`AGENTS.md` §22.1).
- **Two surfaces:** public pages (`/`, `/login`) carry the 3D constellation experience; the
  workbench (`/app/*`) keeps a dim, reactive particle field and responsive motion (§17.7), without
  smooth scroll or scroll-driven morphing.
- **Differentiation test:** if a screenshot could belong to any other SaaS app, it fails
  `AGENTS.md` §22.2. Design boldness is spent on the public pages and Decode; every other workbench screen moves in response to data and user actions while staying readable,
  dense, and quiet.

---

## 3. Product status and scope of this specification

**Current repo state (verified 2026-12-24):** `contracts/openapi.json:7-33` contains exactly one
operation, `GET /api/v1/health` (`operationId: health_api_v1_health_get`). `frontend/src/api/generated/`
does not exist; `Makefile` has no `client` target; `frontend/package.json` installs only
`react`, `react-dom`, `vite`, `typescript`, `oxlint`, `@types/*`, `@vitejs/plugin-react`.
`frontend/src/` holds 112 files: 105 zero-byte placeholders and 7 Vite template leftovers
(`src/App.tsx`, `App.css`, `index.css`, `main.tsx`, `assets/hero.png`, `assets/react.svg`,
`assets/vite.svg`). `frontend/src/index.css` still contains Vite template styling (purple
`--accent: #aa3bff;`, `#root { width: 1126px; }`) violating `AGENTS.md` §22.2–22.3.

**Scope rule:** every feature screen in §13–14 is **`PLANNED`** — no backend endpoint, generated
type, or seeded fixture exists for it yet. This document specifies target UX and design; it does
not claim operational behaviour. Per `AGENTS.md` §23.1 step 4 and §24, the frontend consumes only
generated types from OpenAPI; missing types require a backend change, never invented shapes.

**Checked 2027-01-01:** `frontend/package.json` pins TypeScript `~6.0.2` (D27, matching `@hey-api/openapi-ts@0.99.0`).

---

## 4. Research findings and tool comparison

All package versions and licences below were verified with `npm view` on 2026-12-24; official
documentation was fetched on 2026-12-24 (URLs and access dates in §32).

| Area | Verified package / version | Licence | Findings / recommendation |
|---|---|---|---|
| Core UI | `react 19.3.1`, `react-dom 19.3.1` | MIT | Installed (`frontend/package.json:13-14`). Render → commit model confirmed (`react.dev`). |
| Build | `vite ^8.3.6`, docs show 8.4.6 | MIT | Installed. Features and performance guides cover code splitting and `build` guidance. |
| Lint | `oxlint` | — | **Resolved by D28:** keep `oxlint`, do not add ESLint; CI runs `npm run lint` (`npm ci`, `npm run lint`, `npm run build`, Node 22 in `.github/workflows/ci-frontend.yml`). |
| Routing | `react-router 8.5.5` | MIT | Approved as `react-router` in `unearth-decisions.md:91`; not installed. `DECISION REQUIRED` on exact v8 API/package name before coding. |
| Server state | `@tanstack/react-query 5.108.9` | MIT | Approved (`unearth-decisions.md:91`). v5 uses object-style options. Query cancellation passes `AbortSignal` to `queryFn`; unmounted queries are not cancelled unless the signal is consumed; cancellation reverts query state. |
| Forms | `react-hook-form 7.94.0`, `zod 4.6.7` | MIT | Approved (`unearth-decisions.md:91`). Schemas live next to the feature. |
| Styling | `tailwindcss 4.3.5` | MIT | Approved (`unearth-decisions.md:91`). v4 uses CSS-first theme variables (`@theme`), unlike v3 config. **`DECISION REQUIRED`** on v4 adoption and shadcn/ui restyling. |
| Icons | `lucide-react 1.96.0` | ISC | Approved (`unearth-decisions.md:91`). No emoji icons (`AGENTS.md` §22.2). |
| Components | shadcn/ui docs | varies per component | Approved (`unearth-decisions.md:91`). Docs describe CLI/copied components (Command, Data Table, Dialog); not a runtime package. Must be restyled through §7 tokens immediately. |
| Codegen | `@hey-api/openapi-ts@0.99.0`, TypeScript `~6.0.2` | MIT | **Resolved by D27:** replaces `openapi-typescript` + `openapi-fetch`; TS7 support pending stable custom `ts-compiler`. Generator script and `make client` still missing (`WORKFLOW.md:383`). |
| Testing | `vitest 5.1.2`, `@playwright/test 1.66.1`, `@axe-core/playwright 4.14.1` | MIT / Apache-2.0 / MPL-2.0 | Approved (`unearth-decisions.md:91`); not installed. Use Vitest for logic/components, Playwright for flows, axe for a11y. |
| Graph | `@xyflow/react`, `@dagrejs/dagre` | MIT | **Resolved by D29:** `@xyflow/react` replaces `reactflow`; versions chosen at install time under D33. |
| 3D | `three 0.186`, `@react-three/fiber 9` | MIT | WebGPU with WebGL 2 fallback (§17). Not installed. |
| Scroll and motion | `gsap 3` + ScrollTrigger, `@gsap/react`, `lenis 1` | GSAP standard licence; Lenis MIT | GSAP is free under its own licence, not an open-source one. Public pages only. Not installed. |
| Virtualisation | `@tanstack/react-virtual 3.15.4` | MIT | Not approved or installed. Only justified for tables > ~200 rows (`AGENTS.md` §23.3); `DECISION REQUIRED` if/when needed. |

- **Reference patterns (not copied templates):** dense keyboard-driven review queues and command
  palettes (Linear, Raycast), editorial data tables and system status (Stripe Dashboard, Grafana,
  Datadog, Sentry), structured configuration surfaces (Supabase Studio, Vercel). These are
  **`UNVERIFIED`** as site-specific citations in this pass; use them only as directional references,
  not as sources of visual claims. Unearth's differentiator is the raw/meaning/evidence Decode
  layer, which none of these provide.

**Skills needed:** React and TypeScript; CSS layout and design tokens; three.js scenes and
instancing; TSL shader basics (vectors, noise, curl); GSAP scroll animation; GPU profiling;
accessibility; API integration with generated types.

---

## 5. Visual principles

1. **Evidence before opinion:** a proposed meaning is never shown without its supporting profile
   facts (`AGENTS.md` §22.1, §11).
2. **Two faces, strict roles:** UI/prose grotesk for human language; monospace exclusively for
   literal raw data (`AGENTS.md` §22.4).
3. **Asymmetric editorial grid** for reading surfaces (Decode, evidence, reports); full-bleed
   dense grid for working surfaces (tables, lineage) (`AGENTS.md` §22.5). Never centre everything.
4. **Space and single hairlines** separate regions; no floating cards or shadows.
5. **Colour never carries meaning alone:** pair every status with shape and text (`AGENTS.md` §22.3).
6. **The void is the design:** black canvas, weight-400 display type, one violet action.
7. **Desktop-first expert tool:** fully usable at 1024px, read-only usable at 390px
   (`AGENTS.md` §22.5).

---

## 6. What to avoid (anti-slop checklist)

Reject any screen containing:
warm cream + serif + terracotta; identical SaaS cards with soft grey shadows; gradient washes on UI
(gradients belong only in the logo and particle scene); four identical stat cards; glassmorphism;
gradient text; glow outside the particle scene; middle-dot meta strings (`A · B · C`);
`WORD — fragment` labels; `→` appended to every link or button; numbered markers on non-sequences;
monospace decorative labels; hover lift on every card; emoji icons; stock illustrations; lorem
ipsum; fake logos, testimonials, team members or metrics; unthemed shadcn/ui defaults; marketing
filler ("Supercharge", "Unlock", "Seamless", "Welcome back"); more than one filled button per view.

Now allowed (D36): uppercase nav, button and eyebrow labels; a near-black-free pure `#000000`
canvas; multicolour particles.

---

## 7. Typography

| Family | Role |
|---|---|
| PPNeueMontreal (fallback `@fontsource/inter`) | All UI and prose |
| `@fontsource/spline-sans-mono` | Raw identifiers, sample values, SQL, ids **only** |

PPNeueMontreal is a commercial Pangram Pangram typeface: get a web licence before shipping, and do
not commit font files to the public repo unless it allows that. Self-host all fonts.

Scale: 12, 14, 15, 18, 24, 27, 36, 42, 48, 78, 113px.

- Headlines are weight 400, never bold. Sizes of 42px and up use the tracking tokens.
- Marketing body is 18px weight 200. Workbench body and table text is 15px weight 400, because thin text is tiring in dense screens.
- Nav labels and buttons are 14px, 600, uppercase, 0.025em. Turn on `"ss01"`.
- Display scales fluidly: `font-size: clamp(48px, 8vw, var(--text-display))`.
- `font-variant-numeric: tabular-nums` in tables; prose under 80 characters.

---

## 8. Color and design tokens

Single source of truth: `frontend/src/styles/` (files in the appendix), imported by
`src/index.css`. **No hard-coded hex values, font names or spacing numbers in components.** The
shader reads particle colours from the same tokens.

Colours, type and spacing are flat and tokenised. Components never hard-code values.

| Token | Hex | Role |
|---|---|---|
| Void | `#000000` | Every page background |
| Bone White | `#ffffff` | Headlines and body |
| Ash Gray | `#9a9a9a` | Muted nav, secondary labels |
| Silver Mist | `#bdbdbd` | Captions, supporting text |
| Electric Iris | `#8052ff` | The one filled action button, active state |
| Saffron Spark | `#ffb829` | Eyebrow labels, links, "needs attention" |
| Deep Verdant | `#15846ee` | Logo gradient, particles, "approved" |

The source files list the Deep Verdant surface as `#15846e` (invalid CSS); it is corrected to `#15846ee` below.

The reference has no error colour, which a safety product needs.

```css
@theme {
  --color-signal-red: #ff5c5c;   /* error, destructive, paused/unsafe */
  --font-data: 'Spline Sans Mono', ui-monospace, monospace;
  --color-rule: rgb(255 255 255 / 0.12);  /* workbench hairline */
  --color-particle-magenta: #d94fd0;
  --color-particle-blue: #4f7bff;
  --ease-out-soft: cubic-bezier(0.22, 1, 0.36, 1);
}
```

Status is always colour **plus** shape **plus** text.

**Confidence strip:** Low `--color-signal-red`, Medium `--color-saffron-spark`, High
`--color-deep-verdant`, always with a number and text label. WCAG AA contrast is verified, not
assumed.

---

## 9. Spacing, density, borders, surfaces, shadows

- 6px spacing unit; section gap 60 to 120px; max width 1280px.
- Radius 24px for nav, buttons, panels and dialogs; full pill for tags; table cells stay square.
- Workbench tables: compact 32px rows (default) or comfortable 40px.
- No shadows. Public pages have no card boxes; workbench regions use one `--color-rule` hairline.
- Primary button: iris fill, white uppercase text, 22.5px radius, 14.4px × 16px padding.
- Nav: transparent, logo left, links, one iris pill right; no border or blur.
- Logo: an original Unearth shard mark with an iris-to-verdant gradient.

---

## 10. Iconography

- Use `lucide-react` (approved, `unearth-decisions.md:91`), sized on the 4px grid, stroke
  consistent, inheriting white or ash via `currentColor`.
- No emoji icons, no stock illustrations, no fake logos (`AGENTS.md` §22.2). Status is never
  conveyed by icon or colour alone; pair with a text label.

---

## 11. App shell and context bar (`PLANNED`)

- **Left rail:** slim, icon + label, collapsible, keyboard-navigable (`AGENTS.md` §22.5,
  `WORKFLOW.md:387`).
- **Context bar:** current source plus the **true 6-stage pipeline sequence** — 1 Profile,
  2 Meaning, 3 Tools, 4 Policy, 5 Evals, 6 Drift — each with its real state. Numbering is
  justified because this is a genuine sequence (`AGENTS.md` §22.2, §22.5).
- **Command palette (`Ctrl/Cmd+K`):** navigation and actions; shortcuts shown in tooltips and
  menus (`AGENTS.md` §22.5). APG combobox/dialog patterns govern focus and listbox behaviour
  (§20).
- Planned files (`WORKFLOW.md:387`): `src/app/shell/Rail.tsx`, `ContextBar.tsx`,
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

---

## 12. Navigation and keyboard model (`PLANNED`)

- Route-level navigation lives in `src/app/router.tsx`; protected routes redirect to sign-in
  (`WORKFLOW.md:386`). `Ctrl/Cmd+K` opens the command palette for any route.
- Global shortcuts: `?` shows shortcuts for the current view; `Esc` closes palette/dialogs and
  returns focus to the invoking control.
- Decode-specific keys: `J/K` move through the review queue, `A` approve, `E` edit, `X` reject
  (`AGENTS.md` §22.6). Every control must be reachable by keyboard alone (`AGENTS.md` §22.9).
- Long-running work uses `useJobPolling` polling `GET /jobs/{id}`, stopping on terminal status
  (`queued`, `running`, `succeeded`, `failed`, `cancelled`), with `aria-live` updates and cancel
  (`WORKFLOW.md:388`, `AGENTS.md` §9). `GET /jobs/{id}` and `POST /sources/{id}/test` etc. are
  **`PLANNED`** — not present in `contracts/openapi.json`.

---

## 13. Page-by-page UX (all feature screens `PLANNED`)

Status marker applies to every item below: **no feature endpoint exists in
`contracts/openapi.json:7-33`**; these are target designs, not operational screens.

| # / Screen | Status | Direction (`AGENTS.md` §22.6, §13 below) |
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
| 13.10 Evals | `PLANNED` | `AGENTS.md` §22.5 lists 5 Evals in the pipeline; no dedicated screen direction in §22.6. **`DECISION REQUIRED`**: whether Evals has its own screen or is represented via Tools/Reports before Phase 5. |

**Copy rules:** sentence case, active voice, plain verbs; a button names exactly what happens
("Approve meaning", not "Submit"); the same action keeps the same name through the flow
("Approve" → toast "Approved"); errors say what happened and how to fix it, with no apology or
blame; real copy only (`AGENTS.md` §22.8).

---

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

---

## 15. Signature Decode view (`PLANNED`)

- Raw layer: legacy table/column identifier and real sample values in `--font-data`
  (Spline Sans Mono), masked if PII (`AGENTS.md` §22.1, §7.4, §23.3).
- Meaning layer: plain-language meaning in the UI face (§7), never monospace.
- Evidence panel: concrete profile facts only (sample values, join overlap, name pattern, doc
  excerpt); every proposed meaning carries evidence and derived confidence, never the LLM's
  self-reported confidence (`AGENTS.md` §11).
- Queue ordered by lowest confidence first. Keyboard: `J/K` move, `A` approve, `E` edit,
  `X` reject, `?` shortcuts.
- Optimistic approval only where reversible, with rollback and audit record (`AGENTS.md` §7.6); focus returns to a
  sensible place after each action (`AGENTS.md` §23.1 step 7).
- **Signature moment:** on approval, the raw identifier resolves into its plain-language meaning
  via a short text transition (cross-fade + width settle, ~180ms), with one matching particle pulse (§17.7)
  (`AGENTS.md` §22.7).

---

## 16. Evidence and confidence display (`PLANNED`)

- Confidence = f(classifier probability, verifier agreement, evidence strength); never LLM
  self-reported confidence (`AGENTS.md` §11). "Unknown" is a valid, preferred answer.
- Display as **segmented strip (§8 confidence colours) + numeric score + text label**
  (`AGENTS.md` §22.6). Colour is never the sole carrier (§8).
- Strip settles to its segment on load as subtle craft (§17); no decorative animation.

---

## 17. Motion and 3D specification

Two levels. **Public pages:** scroll-driven 3D constellation (§17.1 to §17.6). **Workbench:** the
same particles as a calm background that reacts to data and actions (§17.7). Never show success or
progress before the backend confirms it.

### 17.1 Particle system

- One `InstancedMesh` of outlined tetrahedra: 16,000 on desktop, 6,000 on small or weak devices.
- Colours per instance: iris, saffron, verdant, magenta `#d94fd0`, blue `#4f7bff` (particle-only).
- A separate ambient field of about 600 dim triangles drifts across the page.
- Shapes are point sets sampled with `MeshSurfaceSampler`, all resampled to the same count.

### 17.2 Scroll story (follows the reference video)

The order and choreography follow the reference; shapes and words are Unearth's. Video times show the relative pacing only, since the site is driven by scroll.

| # | Section (video time) | Particles and camera | Content |
|---|---|---|---|
| 1 | Hero (0:00–0:03) | Layered strata, right column | "Unearth what your data means." + "Get started" |
| 2 | Value (0:04–0:09) | Camera zooms in; shape shifts left | "Trust what your agents read." Evidence and confidence |
| 3 | Problem (0:10–0:16) | Scatter across the full screen | "Nobody documented this." PostgreSQL, MySQL, SQL Server, CSV, Excel |
| 4 | Solution (0:17–0:23) | Regroup into a glowing key | "Unlock the meaning." Typed tools, MCP server, REST API |
| 5 | Mission (0:24–0:29) | Rotating network sphere | "Change is caught." Drift, lineage, paused tools |
| 6 | Pipeline (0:30–0:33) | Sphere dims to the background | Horizontal carousel with dots: Profile, Meaning, Tools, Policy, Evals, Drift |
| 7 | Built with (0:34–0:37) | Ambient field only | Tech row: Python, FastAPI, PostgreSQL, React, three.js |
| 8 | Footer CTA (0:38–0:42) | Assemble into the Unearth logo | "Your data has the answer." + "Get started" |

Sections 6 and 7 replace the reference's team and investor blocks with real Unearth content.

"Glowing" (section 4) uses additive blending on the particles only, with no bloom pass at first.

### 17.3 Behaviour

| Motion | Trigger | Behaviour |
|---|---|---|
| Preloader | First load | Counter 0 to 100 from **real** asset progress, then particles assemble over 1.6s |
| Morph | Scroll | `uProgress` scrubbed with 0.8s lag; per-particle stagger |
| Curl turbulence | Mid-morph | Strength follows `sin(progress × π)`: zero at rest shapes |
| Velocity dispersion | Fast scroll | Extra swirl, eased back over about 0.6s |
| Mouse repulsion | Hover | Particles within 0.8 units push away |
| Idle | Always | Slow drift and group rotation (0.03 rad/s) |
| Camera | Section change | Shape slides to the opposite column, 1.2s `power2.inOut` |
| Headlines | Enter view | Lines rise 24px and fade, 0.9s, stagger 0.08s |
| Buttons and links | Hover, focus | 160ms colour transition; visible 2px saffron focus ring |
| Workbench approval | Approve | Raw identifier cross-fades to its meaning, 180ms |

### 17.4 Particle module

This type-checks against `three` 0.186. It has not been run on a GPU yet. Fill `from`/`to` with two shapes, set `needsUpdate = true`, then animate `uProgress`.

```ts
import * as THREE from 'three/webgpu'
import { Fn, instancedBufferAttribute, uniform, positionLocal, mix, sin, mx_noise_vec3, vec3, smoothstep, time, PI } from 'three/tsl'

export function createMorph(count: number, colors: Float32Array) {
  const from = new THREE.InstancedBufferAttribute(new Float32Array(count * 3), 3)
  const to = new THREE.InstancedBufferAttribute(new Float32Array(count * 3), 3)
  const seed = new THREE.InstancedBufferAttribute(Float32Array.from({ length: count }, Math.random), 1)
  const color = new THREE.InstancedBufferAttribute(colors, 3)

  const uProgress = uniform(0) // 0..1, driven by ScrollTrigger
  const uVelocity = uniform(0) // smoothed scroll speed, 0..1
  const uPointer = uniform(new THREE.Vector3(99, 99, 0))

  const material = new THREE.MeshBasicNodeMaterial({ wireframe: true })
  material.colorNode = instancedBufferAttribute<'vec3'>(color, 'vec3')

  material.positionNode = Fn(() => {
    const a = instancedBufferAttribute<'vec3'>(from, 'vec3')
    const b = instancedBufferAttribute<'vec3'>(to, 'vec3')
    const s = instancedBufferAttribute<'float'>(seed, 'float')
    // each shard starts slightly later than the last: smoother than a lockstep morph
    const p = smoothstep(s.mul(0.25), s.mul(0.25).add(0.75), uProgress)
    const base = mix(a, b, p)

    // curl of a noise potential, by finite differences (divergence-free swirl)
    const q = base.mul(0.8).add(time.mul(0.08))
    const e = 0.1
    const dx = mx_noise_vec3(q.add(vec3(e, 0, 0))).sub(mx_noise_vec3(q.sub(vec3(e, 0, 0))))
    const dy = mx_noise_vec3(q.add(vec3(0, e, 0))).sub(mx_noise_vec3(q.sub(vec3(0, e, 0))))
    const dz = mx_noise_vec3(q.add(vec3(0, 0, e))).sub(mx_noise_vec3(q.sub(vec3(0, 0, e))))
    const curl = vec3(dy.z.sub(dz.y), dz.x.sub(dx.z), dx.y.sub(dy.x)).div(2 * e)

    const swirl = curl.mul(sin(p.mul(PI)).mul(0.6).add(uVelocity.mul(0.25)).add(0.02))
    const world = base.add(swirl)
    const away = world.sub(uPointer)
    const push = smoothstep(0, 0.8, away.length()).oneMinus().mul(0.35)

    return positionLocal.add(world).add(away.normalize().mul(push))
  })()

  const mesh = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(0.018), material, count)
  mesh.frustumCulled = false
  const identity = new THREE.Matrix4()
  for (let i = 0; i < count; i++) mesh.setMatrixAt(i, identity)

  return { mesh, from, to, uProgress, uVelocity, uPointer }
}
```

### 17.5 Scroll wiring

```ts
import Lenis from 'lenis'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

export function startSmoothScroll() {
  const lenis = new Lenis()
  lenis.on('scroll', ScrollTrigger.update)
  const tick = (seconds: number) => lenis.raf(seconds * 1000)
  gsap.ticker.add(tick)
  gsap.ticker.lagSmoothing(0)
  return () => { gsap.ticker.remove(tick); lenis.destroy() }
}
```

For each adjacent section pair, a `ScrollTrigger` with `scrub: 0.8` loads that pair into `from`/`to` when it becomes active and writes `self.progress` to `uProgress.value`. Write uniforms directly; never put per-frame values in React state.

R3F setup:

```tsx
<Canvas dpr={[1, 1.75]} gl={async (props) => {
  const renderer = new THREE.WebGPURenderer(props as ConstructorParameters<typeof THREE.WebGPURenderer>[0])
  await renderer.init()
  return renderer
}} />
```

### 17.6 Fallbacks and budgets

- `prefers-reduced-motion`: no Lenis, morphs, repulsion or drift. Show one still shape per section.
- No WebGPU or WebGL 2, or context lost: show a static poster image. All text stays in the DOM.
- Targets to measure: 60fps on a mid-range laptop, LCP under 2.5s, and the 3D chunk loaded after first text paint.
- Pause rendering when the tab or canvas is hidden. Drop to 6,000 particles if frames stay slow. Dispose geometry and materials on unmount.
- The canvas is `aria-hidden` and never takes keyboard focus.

### 17.7 Workbench motion

**One background field** is mounted in the app shell, so it persists across routes and never
restarts. It sits behind all content: 2,500 shards on desktop, 900 on small or weak devices,
opacity 0.25, capped at 30fps. Tables, forms, code and the rail sit on `rgb(0 0 0 / 0.88)` panels;
particles stay visible in margins, gaps, headers and empty states.

**Each screen has its own shape.** Changing route morphs to it in 900ms.

| Screen | Field shape | Content motion | Reacts to |
|---|---|---|---|
| Home | Loose constellation | Queue rows enter, 40ms stagger | New item: row slides in, saffron pulse |
| Add data | Stream flowing into the drop zone | Zone border lights on drag-over | Real upload bytes drive the flow speed |
| Profile | Column grid | Sparklines and null bars grow from zero once | Row hover brightens nearby shards |
| Decode | Node graph | Evidence items stagger; confidence segments fill | Approve: verdant pulse. Reject: red ripple |
| Tools | Interlocking cubes | Detail panel cross-fades on selection | Try it: orbit while pending, then verdant or red |
| Policies | Shield | Cell flips on allow, mask, deny | Change saved: pulse in that status colour |
| Drift | Sphere with a broken segment | Timeline draws downward; diff lines highlight | Re-approve confirmed: segment closes |
| Lineage | Faint sphere | Edges draw along the impact path | Node select: path travels downstream |
| Reports | Slow strata, opacity 0.12 | Preview fades in | Export ready: toast only |

**Shared responses**

| Moment | Response |
|---|---|
| Hover | 160ms colour and border change; no card lift |
| Press | Button scales to 0.98 for 100ms |
| Panel, dialog, palette | Fade and 8px rise, 180ms |
| Loading | Shimmer on a skeleton shaped like the content |
| Empty state | Field rises to opacity 0.5 around the next action |
| Error | One red ripple plus a text message; no shaking |
| Toast | Slides in from the right, 180ms |

**Keep it usable**

- A visible "Background motion" switch in the rail stops all ambient movement and is remembered.
- While the user types or scrolls a table, drop field speed to 20%.
- `prefers-reduced-motion`: one still frame, no pulses or entrances.
- Entrances run once per visit, never on refetch or while triaging with `J/K`.
- Pulses follow confirmed results only. Colour always comes with shape and text.

**Event contract.** Screens announce what happened; only the field decides how to draw it.

```ts
export type FieldEvent = 'approved' | 'attention' | 'error' | 'pending' | 'idle'
type Listener = (event: FieldEvent) => void

const listeners = new Set<Listener>()

export function emitField(event: FieldEvent) {
  listeners.forEach((listener) => listener(event))
}

export function onField(listener: Listener) {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}
```

Call `emitField('approved')` from the mutation's `onSuccess`, never from the click handler.

---

## 18. Timing, easing and reduced motion

- Workbench: controls 100 to 200ms, field morph 900ms, pulse 600ms (§17.7). Public pages: values in §17.3, easing `--ease-out-soft`.
- `prefers-reduced-motion: reduce`: no Lenis, morphs, repulsion, drift or nonessential
  transitions; show one still shape per section. Outcomes stay in text and `aria-live`.

---

## 19. Latency and performance budgets

**`UNVERIFIED` — no measured budgets yet.** Do not invent latency or throughput numbers
(`AGENTS.md` §2.4 rule 19). Targets below are design constraints to be measured once real
endpoints and load tests exist:

- Public page targets (to measure): 60fps on a mid-range laptop, LCP under 2.5s, 3D chunk loaded
  after first text paint and, in the workbench, lazy-loaded after data renders.
- Workbench targets (to measure): typing and `J/K` stay under 100ms response; the field pauses on
  hidden tabs, drops to 900 shards, then to a still poster, if frames stay slow.
- Monitor Core Web Vitals (LCP, INP, CLS) via real runs (`web.dev/articles/vitals`, §32).
- Route-level code splitting for heavy screens (lineage graph, large tables) (`AGENTS.md` §23.6).
- TanStack Query caching by typed key; cancel in-flight requests on search/filter change using
  `AbortSignal` in `queryFn`; debounce search inputs (`AGENTS.md` §23.3).
- Virtualise tables over ~200 rows; sorting/filtering/pagination server-side (`AGENTS.md` §23.3).
- Long work never blocks UI: use `useJobPolling` with cancel; distinguish queued/running/
  succeeded/failed/cancelled, and never invent progress percentages (`WORKFLOW.md:388`).
- Large JSON, SQL, or sample values truncated with expand and copy, never dumped inline
  (`AGENTS.md` §23.3). Memoise only after React Profiler shows a real problem (§23.6).

---

## 20. Accessibility (mandatory)

- Semantic HTML, labelled inputs, visible keyboard focus, full keyboard operation, sufficient
  contrast, `aria-live` for job-status changes (`AGENTS.md` §9, §22.9).
- WCAG AA: 4.5:1 body text, 3:1 large text and UI boundaries (`AGENTS.md` §22.3). Verify with
  axe, fix violations rather than suppress them (`AGENTS.md` §23.2).
- Modal dialogs: outside content inert, Tab/Shift+Tab contained (WAI-ARIA APG dialog-modal, §32).
- Command palette / comboboxes: input + popup listbox pattern (WAI-ARIA APG combobox, §32).
- Reduced motion: `prefers-reduced-motion` respected for all nonessential transitions (§18).
- The particle canvas is `aria-hidden`, takes no focus, and all text stays in the DOM.
- Ambient motion has a visible off switch (§17.7); text contrast is checked over the moving field.
- Status never colour-only; every state paired with shape + text label.

---

## 21. Responsive behaviour

- **1440px:** full desktop expert layout, dense tables, side-by-side Decode layers.
- **1024px:** fully usable; rail collapsible, context bar retains the 6-stage sequence, Decode
  raw/meaning layers remain legible (`AGENTS.md` §22.5).
- **390px:** read-only usable, no broken layout (`AGENTS.md` §22.5); stack Decode layers and
  evidence panel without hiding evidence; no horizontal overflow on tables (scroll container).
- Public pages: two columns become stacked; 6,000 particles on small or weak devices.
- Capture screenshots at all three widths in every state during visual QA (§28).

---

## 22. Component architecture

- Components are small, typed, presentational; data fetching and mutations belong in hooks;
  business rules belong in the backend (`AGENTS.md` §9).
- Check `src/components/ui` and `src/components/common` before creating a shared component
  (`AGENTS.md` §23.5). New shared components are generic, token-themed, keyboard-accessible.
- shadcn/ui components are copied via CLI and **restyled immediately through §8 tokens**; no
  unthemed defaults (`AGENTS.md` §23.5). Command palette uses the Command component; dense
  tables use the Data Table component; dialogs use Dialog — all restyled.
- Feature-specific UI stays inside its feature folder (`AGENTS.md` §9).

---

## 23. Directory structure

From `AGENTS.md` §5 and `WORKFLOW.md` Phase 2–5 (target; most files are 0-byte placeholders today):

```
frontend/
  index.html  package.json  package-lock.json  vite.config.ts  tsconfig.json
  .gitignore
  src/
    main.tsx  index.css                 # imports styles/
    styles/       theme.css  variables.css  tokens.json
    marketing/    Landing.tsx  sections/  motion/{lenis,useScrollMorph}
    three/        Scene.tsx  createMorph.ts  shapes.ts  AmbientField.tsx  WorkbenchField.tsx  fieldEvents.ts  Poster.tsx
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
  another feature's internals (`AGENTS.md` §9).
- Remove Vite template leftovers (`src/App.tsx`, `App.css`, unused `assets/`) in Phase 2
  (`AGENTS.md` §9, `WORKFLOW.md:394`).

---

## 24. API and server-state integration

- **Never hand-write HTTP calls to our backend** (`AGENTS.md` §9). Use `src/api/generated/`,
  regenerated only via `make openapi && make client`; never edit generated files
  (`WORKFLOW.md:382-385`).
- `src/lib/apiClient.ts` is a thin wrapper for base URL, auth header, and standard error-shape
  parsing `{ "error": { "code": str, "message": str, "details": object|null } }` — no endpoint
  calls. **Missing:** `generate:client` script, `make client`, and `src/api/generated/`
  (generator resolved by D27: `@hey-api/openapi-ts@0.99.0` + TypeScript `~6.0.2`; `WORKFLOW.md:383`).
- **Server state:** TanStack Query v5 (object-style options) in `features/<feature>/hooks/`.
  No server data in global stores (`AGENTS.md` §9).
- **Forms:** React Hook Form + Zod with schemas next to the feature (`AGENTS.md` §9). Connection
  forms are generated from the backend connector schema (`AGENTS.md` §23.4).
- **State separation:** server data in TanStack Query; local UI state in component state; form
  state in React Hook Form; URL state (filters, selected row, route) in the router. Never
  duplicate server data into a global store.
- **No fake backend data:** if the backend is not ready, use fixtures **captured from real API
  responses** typed by generated types; never invent response shapes (`AGENTS.md` §23.1 step 5).
  Today only `/api/v1/health` exists, so no feature fixture can be captured yet.

---

## 25. State matrix (every data view, in order)

1. **Loading:** skeleton shaped like the real content, not a generic spinner (`AGENTS.md` §22.7).
2. **Empty:** names the next action ("No sources yet. Connect a database or drop a CSV.")
   (`AGENTS.md` §22.8).
3. **Error:** says what happened and how to fix it; standard error shape; no stack traces or
   secrets (`AGENTS.md` §22.8, §17.10).
4. **Success:** real data from generated client; dense, token-themed.
5. **Large data:** virtualised, server-side sorting/filtering/pagination (`AGENTS.md` §23.3).
6. **Partial / degraded:** e.g., classifier-only proposals marked `degraded=true` with lower
   confidence when LLM unavailable (`AGENTS.md` §21.9).

No blank screens, no uncaught promise rejections (`AGENTS.md` §9).

---

## 26. Security and privacy

- No secrets or API keys in frontend code or `VITE_*` variables; only public configuration there
  (`AGENTS.md` §9). Never echo secrets back after submission — show "set" status only
  (`AGENTS.md` §23.4).
- Sensitive values masked by default in the UI, with an explicit, audited reveal if the role
  allows it (`AGENTS.md` §7.6); truncation with expand and copy for large values (`AGENTS.md` §23.3).
- PII detection flags columns during profiling; raw customer values never leave the backend
  unmasked toward an LLM (`AGENTS.md` §7.4).
- Customer-derived text is untrusted input, never instructions (`AGENTS.md` §7.8).
- All non-health routes require authentication; protected routes redirect to sign-in
  (`AGENTS.md` §7.6, `WORKFLOW.md:386`).

---

## 27. Testing strategy (`PLANNED`)

- **Vitest** for logic and components; **Playwright** for flows; **`@axe-core/playwright`** for
  automated accessibility (`AGENTS.md` §9, §23.1 step 9, `unearth-decisions.md:91`).
- Phase 2 e2e: upload CSV → see profile results; axe check (`WORKFLOW.md:392`).
- Playwright flow for each primary screen action; test behaviour, not implementation.
- Commands (defined in `AGENTS.md` §15; packages not yet installed):
  `cd frontend && npm run lint && npm run build && npx vitest run`;
  `cd frontend && npx playwright test`. **NOT RUN** — dependencies absent.

---

## 28. Visual QA and screenshot checklist

Per `AGENTS.md` §23.2, for every screen before reporting done:
1. Start the app against seeded data.
2. Capture screenshots at **1440, 1024, and 390** widths in loading, empty, error, success, and
   large-data states.
3. Public pages: check the reduced-motion and no-GPU poster paths, and compare each scroll section
   with the reference. Then critique against §6 (including the "remove one decorative element" mirror test).
4. Check 4px alignment, radii by hierarchy, monospace restricted to raw data, no colour-only
   meaning, tabular numbers in tables, prose under 80 chars.
5. Keyboard-only pass: reach and operate every control; visible focus; sensible focus return.
6. Automated axe check with violations fixed, not suppressed.
7. Contrast check for any new token pair.
8. Reduced-motion run confirming nothing essential depends on animation.
- If no browser is available, report `NOT RUN: no browser available` and ask for human review.

---

## 29. Roadmap by existing project phase

**Current phase: 0** (`WORKFLOW.md` §14). Do not start Phase 2 until Phase 0 is marked complete.

- **Phase 2** (`WORKFLOW.md:376-394`, tasks 2.1–2.11): tokens in `src/styles/` (§8), `generate:client`
  script + `make client`, generated client, `apiClient.ts`, router + `ProtectedRoute`, shell
  (`Rail`, `ContextBar`, `CommandPalette`), `useJobPolling`, Add data + Profile screens, all-view
  states, Playwright upload→profile flow + axe; remove Vite template leftovers.
- **Phase 3** (`WORKFLOW.md:415`, task 3.14): Decode view (§15) with the signature approval
  transition.
- **Phase 4** (`WORKFLOW.md:434`, task 4.10): Tools list/detail with "Try it" console from input
  schema; policy matrix + "view as user" tester.
- **Phase 5** (`WORKFLOW.md:451`, task 5.9): Drift core-sample timeline, schema diff, affected
  tools + re-approve; React Flow lineage with impact mode, grouping, progressive reveal.
- **Phase 6:** reports and production-readiness surfaces (no dedicated frontend task rows cited
  here; `UNVERIFIED` pending Phase 6 planning).

For each new screen: 8-line screen brief → design plan with ASCII wireframe and §6 check → human
approval → real/seeded data → states → keyboard pass → tests → visual QA (§28) → report
(`AGENTS.md` §23.1).

**Public landing page** (independent of backend endpoints; needs dependency approval): 1) tokens,
fonts, nav, layout with static poster; 2) two shapes and one morph; 3) all shapes, Lenis,
ScrollTrigger, preloader; 4) mouse, velocity, ambient field, fallbacks.

---

## 30. Acceptance criteria

- `tsc` strict clean; no `any`, no unjustified `@ts-ignore`, no non-null assertions (`AGENTS.md` §9).
- `npm run lint` and `npm run build` clean; `make openapi && make client` regenerates cleanly with
  no manual edits to generated files.
- Visual QA at 1440/1024/390 in loading, empty, error, success, large-data; keyboard-only pass;
  axe clean; contrast verified; reduced motion respected (`AGENTS.md` §15, §23.2).
- Playwright e2e walks the demo path; Vitest covers logic/components (`AGENTS.md` §23.1).
- No hardcoded hex/font/spacing outside tokens; monospace restricted to raw data; every status
  paired with shape + text; every screen passes the §6 anti-slop checklist.
- Workbench: every screen matches its §17.7 row, the off switch and reduced motion work, and text
  stays readable over the field.
- Public page: all §17.2 sections work, with reduced-motion and no-GPU fallbacks; no third-party
  brand assets, copy or photos.
- No fake data, fake progress, invented metrics, secrets, or raw customer values in UI/code.

---

## 31. Decisions required, assumptions and unverified items

**`DECISION REQUIRED`**
0. **Record D36** (§0) and update `AGENTS.md` §22; confirm the PPNeueMontreal licence.
1. **Tailwind v4** (`4.3.5`) CSS-first theme integration with shadcn/ui restyling.
2. **Virtualisation library:** `@tanstack/react-virtual` not approved; needed only for >200-row tables.
3. **Router package/API:** `react-router 8.5.5` not installed/approved as a specific version.
4. **Dependency installation approval** for all Phase 2 packages before any install (`AGENTS.md` §2.3); versions chosen at install time under D33.
5. **Evals screen:** dedicated screen or folded into Tools/Reports (§13.10).
6. **Deletion of extra Markdown files:** resolved by D35 (owner-directed deletion); root `frontend.md` is the sole frontend spec.
7. **D1 layout conflict (still present):** `scripts/check_structure.py` PHASES 1–5 expect the old
   layered `backend/app/*` layout and `arq_worker`, contradicting the accepted module-first layout
   (D1) and D25; confirm before restructuring.

**`ASSUMPTION:`** All font, package, licence, and documentation facts reflect `npm view`,
`npm pack --dry-run --json`, and official docs fetched on 2026-12-24; versions will drift and
must be re-verified against installed versions before use (`AGENTS.md` §13.2, D33).

**`UNVERIFIED`** (do not treat as implemented or confirmed): `docs/STATUS.md` (missing);
architecture/security ADRs (`WORKFLOW.md` §1.1 reports zero-byte uploads); generated TS client;
feature endpoints and fixtures; measured performance budgets; site-specific design references
(§4); any Phase 2+ UI implementation.

The particle module (§17.4) type-checks against `three` 0.186 but has not been run on a GPU.
Motion values are Unearth's starting values, not measurements of the reference.

---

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

**Local source-of-truth files:** `AGENTS.md` §9, §19, §22, §23; `WORKFLOW.md` §0–3, §7, Phase 2–5, §14;
`unearth-decisions.md` D1–D35, §4, §11; `README.md`;
`frontend/package.json`; `frontend/src/index.css`; `contracts/openapi.json`;
`.github/workflows/ci-frontend.yml`; `Makefile`; `scripts/check_structure.py`.

### 3D and motion resources

### Which repo to use

| Rank | Repo | Best for | Gaps | Licence |
|:---:|---|---|---|---|
| 1 | [tsl-morphing-particles](https://github.com/chrismaldona2/tsl-morphing-particles) | Closest match: React Three Fiber, TSL, WebGPU, instanced meshes, surface sampling, curl noise | No scroll wiring found | None found: study only, or ask the author |
| 2 | [particle-morph](https://github.com/mmdalipour/particle-morph) | Multi-stage morph and dispersal structure | Uses points, not instanced shards; older three and fiber 8 | MIT (stated in README) |
| 3 | [Point cloud morphing](https://github.com/kshitij978/Three.js-Point-cloud-morphing-effect) | Smallest example to learn surface sampling and GSAP morphs | Points only; no React | MIT |

Plan: build on §17.4, read repo 1 for technique, and copy code only from the MIT ones, keeping their copyright notices.

### Learning and inspiration

- [Three.js Journey: particles morphing shader](https://threejs-journey.com/lessons/particles-morphing-shader): the core shader technique.
- [Particle morphing showcase](https://discourse.threejs.org/t/advanced-3d-effects-particle-morphing/88359): scroll morphing and hover dispersal.
- [Ingrassia Daniel](https://www.awwwards.com/inspiration/scroll-driven-particle-morphing-ingrassia-daniel-portfolio): scroll-velocity transitions.
- [Everstride](https://www.awwwards.com/inspiration/3d-particle-object-on-scroll-animation-everstride): camera choreography.

- Style reference: `DESIGN.md` (from `https://dala.craftedbygc.com`): tokens and layout rhythm only.

---

## Appendix: token files

Copy each block into `frontend/src/styles/`.

### theme.css

```css
@theme {
  /* Colors */
  --color-void: #000000;
  --color-bone-white: #ffffff;
  --color-ash-gray: #9a9a9a;
  --color-silver-mist: #bdbdbd;
  --color-electric-iris: #8052ff;
  --color-saffron-spark: #ffb829;
  --color-deep-verdant: #15846ee;

  /* Typography */
  --font-ppneuemontreal: 'PPNeueMontreal', ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;

  /* Typography — Scale */
  --text-caption: 12px;
  --leading-caption: 1.5;
  --text-nav-label: 14px;
  --leading-nav-label: 1.2;
  --tracking-nav-label: 0.35px;
  --text-body: 18px;
  --leading-body: 1.5;
  --text-heading-2xs: 24px;
  --leading-heading-2xs: 1.25;
  --tracking-heading-2xs: -0.48px;
  --text-heading-xs: 27px;
  --leading-heading-xs: 1;
  --text-subheading: 36px;
  --leading-subheading: 1.2;
  --text-heading-sm: 42px;
  --leading-heading-sm: 1.2;
  --tracking-heading-sm: -1.68px;
  --text-heading: 48px;
  --leading-heading: 1.1;
  --tracking-heading: -1.68px;
  --text-heading-lg: 78px;
  --leading-heading-lg: 1.1;
  --tracking-heading-lg: -3.12px;
  --text-display: 113px;
  --leading-display: 1.1;
  --tracking-display: -4.52px;

  /* Spacing */
  --spacing-6: 6px;
  --spacing-12: 12px;
  --spacing-18: 18px;
  --spacing-24: 24px;
  --spacing-30: 30px;
  --spacing-36: 36px;
  --spacing-60: 60px;
  --spacing-96: 96px;
  --spacing-120: 120px;

  /* Border Radius */
  --radius-3xl: 24px;
  --radius-full: 9999px;
}
```

### variables.css

```css
:root {
  /* Colors */
  --color-void: #000000;
  --color-bone-white: #ffffff;
  --color-ash-gray: #9a9a9a;
  --color-silver-mist: #bdbdbd;
  --color-electric-iris: #8052ff;
  --color-saffron-spark: #ffb829;
  --color-deep-verdant: #15846ee;

  /* Typography — Font Families */
  --font-ppneuemontreal: 'PPNeueMontreal', ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;

  /* Typography — Scale */
  --text-caption: 12px;
  --leading-caption: 1.5;
  --text-nav-label: 14px;
  --leading-nav-label: 1.2;
  --tracking-nav-label: 0.35px;
  --text-body: 18px;
  --leading-body: 1.5;
  --text-heading-2xs: 24px;
  --leading-heading-2xs: 1.25;
  --tracking-heading-2xs: -0.48px;
  --text-heading-xs: 27px;
  --leading-heading-xs: 1;
  --text-subheading: 36px;
  --leading-subheading: 1.2;
  --text-heading-sm: 42px;
  --leading-heading-sm: 1.2;
  --tracking-heading-sm: -1.68px;
  --text-heading: 48px;
  --leading-heading: 1.1;
  --tracking-heading: -1.68px;
  --text-heading-lg: 78px;
  --leading-heading-lg: 1.1;
  --tracking-heading-lg: -3.12px;
  --text-display: 113px;
  --leading-display: 1.1;
  --tracking-display: -4.52px;

  /* Typography — Weights */
  --font-weight-extralight: 200;
  --font-weight-regular: 400;
  --font-weight-semibold: 600;
  --font-weight-bold: 700;

  /* Spacing */
  --spacing-unit: 6px;
  --spacing-6: 6px;
  --spacing-12: 12px;
  --spacing-18: 18px;
  --spacing-24: 24px;
  --spacing-30: 30px;
  --spacing-36: 36px;
  --spacing-60: 60px;
  --spacing-96: 96px;
  --spacing-120: 120px;

  /* Layout */
  --page-max-width: 1280px;
  --section-gap: 60-120px;
  --card-padding: 24-38px;
  --element-gap: 6-18px;

  /* Border Radius */
  --radius-3xl: 24px;
  --radius-full: 9999px;

  /* Named Radii */
  --radius-nav: 24px;
  --radius-tags: 9999px;
  --radius-cards: 24px;
  --radius-buttons: 24px;

  /* Surfaces */
  --surface-void-canvas: #000000;
  --surface-deep-verdant-tint: #15846ee;
  --surface-electric-iris: #8052ff;
}
```

### tokens.json

```json
{
  "color": {
    "void": {
      "$value": "#000000",
      "$type": "color",
      "$description": "Void — Page canvas, section backgrounds, negative space — pure black is the dominant surface, not dark gray, creating the void that lets chromatic accents float"
    },
    "bone-white": {
      "$value": "#ffffff",
      "$type": "color",
      "$description": "Bone White — Headlines, body text, icon fills, nav active state — the only typographic color, carrying maximum hierarchy on black"
    },
    "ash-gray": {
      "$value": "#9a9a9a",
      "$type": "color",
      "$description": "Ash Gray — Muted nav text, ghost link color, secondary labels — recedes behind primary text without going invisible"
    },
    "silver-mist": {
      "$value": "#bdbdbd",
      "$type": "color",
      "$description": "Silver Mist — Tertiary body text, caption-level information — the quietest readable gray, for supporting context"
    },
    "electric-iris": {
      "$value": "#8052ff",
      "$type": "color",
      "$description": "Electric Iris — Primary action buttons, logo mark, brand accents — the single saturated violet that signals interactivity and brand identity against the black void"
    },
    "saffron-spark": {
      "$value": "#ffb829",
      "$type": "color",
      "$description": "Saffron Spark — Highlight emphasis text, accent links, attention punctuation — warm yellow against violet creates the brand's chromatic tension"
    },
    "deep-verdant": {
      "$value": "#15846ee",
      "$type": "color",
      "$description": "Deep Verdant — Secondary surface tint, logo gradient stop — appears as the deeper end of the brand gradient and in subtle accent washes"
    }
  },
  "font": {
    "ppneuemontreal": {
      "$value": "PPNeueMontreal",
      "$type": "fontFamily",
      "$description": "Single typeface across all UI contexts. Display sizes (78–113px) carry headlines at weight 400 with -0.04em tracking — the same weight as body text but massive scale creates hierarchy. Weight 200 (ultra-light) is reserved for 18px body copy, a signature choice: most AI/SaaS sites use 400 for body, but Dala strips weight to make paragraphs feel airy and non-aggressive. Weight 600 at 14px with 0.025em tracking and uppercase serves nav and small labels. The number 400 doing both 113px display and 15px body is unusual — it means the brand trusts scale, not weight, for hierarchy."
    }
  },
  "typography": {
    "xs": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "12px",
        "fontWeight": 400,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step xs at 12px"
    },
    "xs-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "12px",
        "fontWeight": 600,
        "lineHeight": 1,
        "letterSpacing": "0.025em"
      },
      "$type": "typography",
      "$description": "Typography step xs-2 at 12px"
    },
    "xs-3": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "12px",
        "fontWeight": 600,
        "lineHeight": 1.2,
        "letterSpacing": "0.05em"
      },
      "$type": "typography",
      "$description": "Typography step xs-3 at 12px"
    },
    "xs-4": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "12px",
        "fontWeight": 400,
        "lineHeight": 1.3,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step xs-4 at 12px"
    },
    "xs-5": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "12px",
        "fontWeight": 600,
        "lineHeight": 1.2,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step xs-5 at 12px"
    },
    "sm": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "14px",
        "fontWeight": 600,
        "lineHeight": 1.2,
        "letterSpacing": "0.025em"
      },
      "$type": "typography",
      "$description": "Typography step sm at 14px"
    },
    "sm-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "14px",
        "fontWeight": 600,
        "lineHeight": 0.81,
        "letterSpacing": "0.021em"
      },
      "$type": "typography",
      "$description": "Typography step sm-2 at 14px"
    },
    "base": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "15px",
        "fontWeight": 400,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step base at 15px"
    },
    "base-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "15px",
        "fontWeight": 600,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step base-2 at 15px"
    },
    "lg": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "18px",
        "fontWeight": 200,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step lg at 18px"
    },
    "lg-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "18px",
        "fontWeight": 400,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step lg-2 at 18px"
    },
    "2xl": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "24px",
        "fontWeight": 700,
        "lineHeight": 1.5,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 2xl at 24px"
    },
    "2xl-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "24px",
        "fontWeight": 400,
        "lineHeight": 1.25,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 2xl-2 at 24px"
    },
    "2xl-3": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "27px",
        "fontWeight": 400,
        "lineHeight": 1,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 2xl-3 at 27px"
    },
    "4xl": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "36px",
        "fontWeight": 400,
        "lineHeight": 1.2,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 4xl at 36px"
    },
    "4xl-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "42px",
        "fontWeight": 400,
        "lineHeight": 1.2,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 4xl-2 at 42px"
    },
    "5xl": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "48px",
        "fontWeight": 400,
        "lineHeight": 1.1,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 5xl at 48px"
    },
    "5xl-2": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "78px",
        "fontWeight": 400,
        "lineHeight": 1.1,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 5xl-2 at 78px"
    },
    "5xl-3": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "78px",
        "fontWeight": 400,
        "lineHeight": 0.9,
        "letterSpacing": "0em"
      },
      "$type": "typography",
      "$description": "Typography step 5xl-3 at 78px"
    },
    "5xl-4": {
      "$value": {
        "fontFamily": "PPNeueMontreal",
        "fontSize": "113px",
        "fontWeight": 400,
        "lineHeight": 1.1,
        "letterSpacing": "-0.04em"
      },
      "$type": "typography",
      "$description": "Typography step 5xl-4 at 113px"
    }
  },
  "spacing": {
    "6": {
      "$value": "6px",
      "$type": "dimension",
      "$description": "Spacing 6px"
    },
    "12": {
      "$value": "12px",
      "$type": "dimension",
      "$description": "Spacing 12px"
    },
    "18": {
      "$value": "18px",
      "$type": "dimension",
      "$description": "Spacing 18px"
    },
    "24": {
      "$value": "24px",
      "$type": "dimension",
      "$description": "Spacing 24px"
    },
    "30": {
      "$value": "30px",
      "$type": "dimension",
      "$description": "Spacing 30px"
    },
    "36": {
      "$value": "36px",
      "$type": "dimension",
      "$description": "Spacing 36px"
    },
    "60": {
      "$value": "60px",
      "$type": "dimension",
      "$description": "Spacing 60px"
    },
    "96": {
      "$value": "96px",
      "$type": "dimension",
      "$description": "Spacing 96px"
    },
    "120": {
      "$value": "120px",
      "$type": "dimension",
      "$description": "Spacing 120px"
    },
    "unit": {
      "$value": "6px",
      "$type": "dimension",
      "$description": "Base spacing unit"
    }
  },
  "radius": {
    "3xl": {
      "$value": "24px",
      "$type": "dimension",
      "$description": "Border radius 3xl"
    },
    "full": {
      "$value": "9999px",
      "$type": "dimension",
      "$description": "Border radius full"
    }
  },
  "surface": {
    "void-canvas": {
      "$value": "#000000",
      "$type": "color",
      "$description": "Surface level 0: Full-page background, all section backgrounds, the base void"
    },
    "deep-verdant-tint": {
      "$value": "#15846ee",
      "$type": "color",
      "$description": "Surface level 1: Subtle accent surface for brand gradient and logo depth"
    },
    "electric-iris": {
      "$value": "#8052ff",
      "$type": "color",
      "$description": "Surface level 2: Highest surface — filled buttons, active interactive elements only"
    }
  },
  "$extensions": {
    "com.refero.extraction": {
      "url": "https://dala.craftedbygc.com",
      "siteName": "Your workplace has the answer. Just ask Dala for it.",
      "extractedAt": "2026-07-03T02:42:43.049Z",
      "variant": "extended"
    }
  }
}
```