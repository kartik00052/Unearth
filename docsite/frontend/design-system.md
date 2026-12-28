# Design System

**Implementation phase: Phase 2 (design tokens + first screens). Planned, not yet implemented in the application; this documentation site uses the mineral-and-slate palette now (D37).**

---

## Mineral & Slate tokens

Defined once as CSS variables in `frontend/src/index.css` and referenced everywhere; dark mode is possible by overriding tokens only. No hard-coded hex values, font names or magic spacing numbers in components (D15, `AGENTS.md` §22.3).

| Token | Value | Role |
|---|---|---|
| `--limestone` | `#ECEFEA` | Page background |
| `--limestone-2` | `#E1E6E1` | Inset regions, table header |
| `--surface` | `#F6F8F5` | Raised panels, popovers |
| `--bedrock` | `#1B2A28` | Primary text, deep green-slate ink |
| `--slate` | `#566663` | Secondary text |
| `--rule` | `#C9D1CC` | Borders and dividers |
| `--malachite` | `#0B7A63` | Primary action, focus ring, "approved" |
| `--malachite-ink` | `#F3FAF7` | Text on malachite |
| `--lapis` | `#34567A` | Informational, links in prose |
| `--sulphur` | `#C99A12` | Needs attention |
| `--cinnabar` | `#B0352B` | Error, destructive, "unsafe" |

Confidence strata run low to high from `--strata-1` (`#B0352B`) through `--strata-3` (`#C99A12`) to `--strata-5` (`#0B7A63`), always paired with a number and text label. Shape follows hierarchy: `--radius-data: 2px` (cells, inputs, tags), `--radius-panel: 6px` (panels, dialogs); spacing is multiples of `--space-unit: 4px` with compact (32 px rows) and comfortable (40 px) densities.

Contrast is verified rather than assumed: body text meets WCAG AA (4.5:1) and UI boundaries meet 3:1. Shadows are almost absent — regions are separated with tone shifts and single rules.

!!! info "D36 visual-system decision"
    D36 (accepted) replaces the D15 palette/fonts and `AGENTS.md` §22 visual rules for the **application frontend** with the "Constellation on Black" system in `frontend.md` (Pure Void `#000000`, uppercase labels, particles on public pages only, `@fontsource/inter` fallback until `PPNeueMontreal` is licensed). The tokens in this table remain the documented mineral-and-slate direction in `AGENTS.md` §22.3 and the palette of this documentation site (D37).

---

## Typography

Two clearly distinct families with fixed roles (D15, `AGENTS.md` §22.4):

- **UI and prose face** — proposed `Schibsted Grotesk`, self-hosted via `@fontsource/schibsted-grotesk@5.3.1` (OFL-1.1, verified with `npm view`): navigation, headings, meanings, buttons, reports.
- **Data face** — proposed `Spline Sans Mono`, self-hosted via `@fontsource/spline-sans-mono@5.3.1` (OFL-1.1): **only** raw legacy identifiers, real sample values, SQL and ids. If it is not literally raw data, it is not monospace.

Type scale from tokens (12 / 13 / 14 / 16 / 20 / 28 / 40), tabular figures for numbers in tables, sentence case everywhere, no all-caps labels, and prose line length under 80 characters.

---

## Tech stack (D27, D28, D29)

| Layer | Choice |
|---|---|
| API client | `@hey-api/openapi-ts@0.99.0` generated from `contracts/openapi.json` — never hand-written or hand-edited |
| TypeScript | app pinned to `~6.0.2` |
| Server state | TanStack Query v5 (object-style options) |
| Linter | `oxlint` (not ESLint, D28) |
| Styling | Tailwind + restyled shadcn/ui components |
| Forms | React Hook Form + Zod |
| Lineage canvas | `@xyflow/react` + `@dagrejs/dagre` layout (D29) |

App shell: slim collapsible left rail, context bar showing the current source and the true 6-stage pipeline sequence (1 Profile, 2 Meaning, 3 Tools, 4 Policy, 5 Evals, 6 Drift), command palette on Ctrl/Cmd+K, desktop-first and read-only usable at 390 px.
