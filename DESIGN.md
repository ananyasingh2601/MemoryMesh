# MemoryMesh — product design system

## Current direction · 5 December 2026

The user requested that the entire interface, including a landing page, take inspiration from [Nixtio's Banking Dashboard UI Design](https://dribbble.com/shots/27627802-Banking-Dashboard-UI-Design). This instruction supersedes the earlier no-landing-page/no-gradient and forest palette guidance. The original design brief is preserved in [docs/design-original.md](docs/design-original.md). All functional evidence, accessibility, truthful-data and local-only requirements continue to apply.

## Reference evidence

The Dribbble page was retrieved through Firecrawl on 5 December 2026. Its listed palette includes `#FDFDFD`, `#898989`, `#AF1F0A`, `#250B0B`, `#5C0605`, `#615E5E`, `#E8A35C` and `#E5B69C`. The linked shot image was downloaded and visually inspected at 1600×1200: `output/design-reference/nixtio-banking.jpg` (local research capture, excluded from version control). [Original shot asset](https://cdn.dribbble.com/userupload/48639574/file/278fe4e0eaa9db95911510e855602387.jpg?resize=1600x1200).

Observed: a dark burgundy top transitioning through red/orange to peach; high-contrast white navigation and introduction; pill selection states; broad white rounded panels; large understated headings and numeric values; restrained borders; separate chart/transaction surfaces. The banking card, financial data and charts are not reused. The reference is a static desktop design, not evidence of a working mobile layout or interaction behavior. Firecrawl branding describes Dribbble's surrounding website, so those font/component values are not treated as the shot's CSS.

MemoryMesh's spacing, exact gradient stops, font stack, radii and responsive behavior below are original implementation choices inspired by the image, not extracted source code or pixel-perfect claims.

## Tokens

| Role | Implementation |
|---|---|
| Canvas | `#F5F2ED`, warm neutral |
| Surface | `#FFFFFF` |
| Primary ink | `#251C1A` |
| Secondary ink | `#685F5B` |
| Brand/link | `#9A2A14` |
| Pale brand surface | `#FFF1E5` |
| Header gradient | `#510B08` → `#8D1709` → `#C9410C` → `#F4BC7C` → canvas |
| Primary action | ink background, white text |
| Dividers / input boundaries | `#E8E0DA` / `#978B84` |
| Verified status | `#35634B` plus explicit status text |
| Review / conflict | `#815016` on `#FFF3D7`, explicit labels and competing evidence |
| Error | `#A82525` |
| Keyboard focus | `#2A5E8B` outline |

Calculated token contrast ratios: ink/white 16.67:1, secondary/white 6.22:1, white/header-orange 4.95:1, link/pale-brand 6.98:1, input boundary/input surface 3.20:1. Keep white introductory text over the dark-to-red portion of the gradient; the peach portion sits behind panels. These checks are not a full accessibility certification.

Typography: local Segoe UI/Arial/system sans, no external font request. Standard body 14px; supporting labels 12–13px; mono only for identifiers and clocks. Page headings 38px desktop/32px mobile; overview heading scales 40–68px with tight line spacing. Medium-weight hierarchy, not bold on every label.

Layout: max content width 1280px, 40px desktop outer margins (24px on medium screens and 16px mobile); 16px panel gutters; 24–32px panel padding. Corners 24–28px for major surfaces, 10–16px for inner controls/data containers, pill navigation/buttons. No ambient glow, stock illustrations, floating fake notifications, pricing, signup or invented financial widgets. Shadows only for disclosure overlays.

## Screens and behaviors

### Overview / landing

Root URL and `#overview` open the introduction. Existing `#workbench`, `#ingest`, `#ledger` and `#evaluation` links remain valid. The brand links to Overview. The hero explains changing memory in plain language. Primary action opens the workbench; other links lead to real evaluation, ingestion and ledger pages.

The example is a real `POST /api/query`, explicitly labeled as a fictional Northstar policy for CSE, cohort 2027, effective/known 4 December 2026. Role buttons change Data Analyst versus Cloud Ops. Display the actual answer/status and exact source excerpt. "Inspect this decision" transfers the chosen context and executes the workbench query. Never substitute a hardcoded answer on failure: show unavailable/retry and disable handoff until success. A request revision prevents a slower earlier response replacing a later choice.

The local inventory reads `GET /api/ledger`, displays returned source count (200+ at the endpoint display cap), and the latest three records. Long reference labels wrap without covering employer names. This is a ledger count, not a global count of active/verified claims. The operation descriptions explain replace/modify/coexist/reject; no fabricated success metrics or testimonials.

### Workbench

White context composer against the warm header. Group employer/role/branch/cohort/predicate separately from effective and knowledge clocks. Keep the explanatory date labels and expandable scenario picker. One primary resolve action, plus real edited-context comparison. Show a notice when the current form differs from the displayed result.

Answer and provenance lead; graph sits alongside on desktop and below on mobile. Display source quotes, selected/excluded decisions, valid/known times, qualitative confidence, and source-record disclosure. Maintain explicit abstentions and all competing evidence. Graph SVG uses theme tokens; keep its keyboard nodes, source inspector and accessible timeline/relationship list. Semantic state is never communicated by color alone.

### Ingest

Source and extraction preview are distinct panels. Preserve explicit issuer and extraction mode, bounded raw text, preview/commit separation, validated spans, quarantine, stale-preview rejection and failures. The empty preview tells users nothing is saved yet. No silent fallback or fake model output. The live runtime status reports actual model availability.

### Ledger

Searchable persistent source/claim table, contained horizontal scroll on small screens, original text and graph inspection. No unqualified global "active" labels. Preserve immutable source IDs and correct subject names, including reused notice numbers.

### Evaluation

Saved measurements only. Summary values derive from the benchmark artifact. Baseline/category tables and mismatch disclosure remain available; highlight MemoryMesh's row with a light warm fill. Keep the synthetic/developer-designed caveat and latency methodology visible. No benchmark redefinition for presentation.

## Responsiveness and verification

The introduction stacks below 700px. Workbench panels stack at the base layout's narrow-screen breakpoint. Navigation becomes a horizontally scrollable row on narrow devices, preserving keyboard access to all links. Tables and the graph scroll in their own containers, never the full page. Use visible focus outlines, native details/summary and button pressed state, live regions for results, labeled inputs, no animated background, and reduced-motion support.

`style.css` supplies established form/data component structure; `theme.css` is a deliberately separate final CSS layer for this visual system and overview layout. `overview.js` handles the new read-only live example/inventory. Existing engine, ingestion, persistence, benchmark and workbench APIs remain the source of truth.

Check real browser flows and inspect screenshots at 1440×900, 1366×768, 768×1024, 390×844 and 320×800. Review long references, data loading, API errors, keyboard navigation, history/comparison and end-to-end ingestion in an isolated database. Record actual results in STATUS.md. Publication remains unauthorized.
