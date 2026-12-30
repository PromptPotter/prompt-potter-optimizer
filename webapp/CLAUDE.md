# webapp — CLAUDE.md

A React app built by Vite into `out/`, mounted at `/` by FastAPI beside `/api/v1`. It re-reads what the server's feed says moved, renders and issues control verbs through `POST /commands/{kind}`; **it never recomputes a score.** Visual identity and copy: `BRAND.md` in the site repo, every value read as `var(--…)`. `dashboard.json`'s guarantees: [`../promptpotter/infrastructure/CLAUDE.md`](../promptpotter/infrastructure/CLAUDE.md) § Persistence — one ingress, two projections.

## Scoring authority

- **No local re-sort, no recomputed mask.** An ordering is a score; masked values, the criterion's text, the knob's parts and the lens vocabulary are served. `lib/derivations/*` group, lay out and format, and introduce no number.
- **A criterion is ONE rendering** (`components/criterion/Criterion`); `lensOf` alone mints `?lens=` / `;lens=`, an `evaluator:<name>=<expression>` laying one part. A slider is one factor in the text of the composite part (`graded_parts.composite`), the pick list the matcher `fitness` names: `lib/derivations/criterion-text.ts` writes and reads them both ways on the served templates (`CellBinding.factor`, `MATCHER_INFO`), and a text it did not write is shown as text. Say **mask** and **lens**.
- **No number kept alive under a changed setup: render `?`**: an edited node parameter, model or prompt field invalidates every measurement at that searchpoint and every number resting on that point (`rests_on`, `lib/state/lineage.tsx::useWithdrawn`, by address). **invalidated** ≠ **divergent** (server counterfactual) ≠ **retired** (what ran). `NodeSurface` emits the WHOLE running config: diff against the seed first.
- **A new served field lands on the record that owns it**: what an arm measured `domain/arm_reading.py::ArmReading`, what else is known of it `domain/dashboard_rows.py::Candidate`, per round `domain/dashboard_rows.py::ServedRound`. **A display field is not done until you have SEEN it render**: a field nothing writes passes every check.
- **Never `?? <default>` on an index miss** (`noUncheckedIndexedAccess` does not enforce it): handle the miss.

## Surface states and invariants

A data-backed surface is `anon` (public preview, demo content), `auth_empty` (nothing selected: no error styling), `warming`, `live`, `loading`, `error`, `offline` (reads stale) or `gone` (the server ANSWERED 404: terminal). Code comments cite the `I*` labels.

- **I1** `loading` resolves to `live`, empty or `error`; a 401 in `anon` is the anon empty state. **I2** Every failure maps to a typed state message, never `<status> <path>`. **I3** A control that looks operable IS operable: every offer a read serves is built for ITS reader (`command_kinds.py::filable`, the dispatcher's own rule); a press that sends one command is one of its subject's served `acts` (`command_payloads.py::Act`), worded, refused, priced, sent and stopped from the act alone (`components/act/ActMenu`: a menu of them, or one as a button), and an act no read offers asks `lib/hooks/useFiles.ts::useFiles` of the subject it files on, never a client guess at who reads. **I4** `anon` never shows authed chrome, authed never anon CTAs. **I5** `anon` fires no auth-gated request beyond the `/me` probe.
- **I6** "Is anything running?" has ONE served answer, `domain/phases.py::ProducerReading`; detached never renders as running. The browser holds no set of live phases, subtracts no clock, and never unmounts run controls on connection loss. Testing `=== "running"` drops a gate-held run to idle: read `RUN_PHASE_INFO` and the served `admission`; `isLive` is the served `live` (`producer.appending`), never attachment.
- **I7** Every error envelope carries an `error_id`. A GONE address stops re-asking and recovers to a live one; existence is the address's own read, never list membership. **I8** A rendered Δ names its floor: ORIGIN is C0 (`vs_origin`), ADOPTED the last crowned candidate (`vs_reference`), which need not be the parent.
- **I9** What config a node RUNS has ONE answer, `GET /campaigns/{id}/pipeline?at=`; every param carries its served `source`, `never_axis`, `pickable` and `role`, and a badge, fold or lock from a client-side diff is the violation.
- **I10** Every data panel rides the one source of its data class ([`lib/CLAUDE.md`](lib/CLAUDE.md) § Display-data sources; the round read for a round, filed or in flight), re-read when the account's feed (`GET /feed`) says its store moved, + the viewed cycle's lines on that same stream, except a topology read moved only by what the account filed (`/pipeline`). **I11** Every optimizer gets the same surfaces where the method permits, and says so where not; features come from served facts.
- **I12** A view reads at a GLANCE (drawn once by the masthead), its PANE and its DETAIL; open views are columns, newest first, and a detail or a node opens in the one side panel (`shell/families.tsx::laidOut`); a phone and a host's page have none, so there a detail reads in its column. Every pane is `components/ui/Pane`, the one frame: its title, toolbar row, one close, read state and detail slot. <!-- probe: git grep -cE "SidePanel|view-head|inspector-card" -- webapp/components/*.tsx == 0 --> Mobile first.

`AccessGate` (dispatcher refusal) exits only by sign-out; `ConsentGate` (a `me.terms_version` mismatch) opens unticked (GDPR/FADP affirmative consent) and exits only by accept; `anon` sees neither.

## The served hierarchy

**Every surface that lists, switches, docks or heads a run renders ONE entry family**, the `domain/hierarchy.py::_HierarchyEntry` subclasses (`HierarchyCampaign`, `HierarchyCycle`; the deep read's `HierarchyEntry` union, where an outer's read outlines each inner campaign as `InnerCampaignOutline` and its cycles as `InnerCycleOutline`, the inner campaign read whole at its own address), minted by `application/hierarchy_listing.py` and `application/hierarchy_subtree.py` alone; their `figures`, `lines` and a cycle's `climb` (the lead line: the selection's measured lift vs origin, then its rates) render as served.

- **One tag exception, `mint`**, served typed as `facts.mint`. <!-- probe: git grep -cE "tagValue\(.*mint" -- webapp == 0 -->
- **One run-state derivation**: a campaign's `state` IS its line cycle's, and a run going beside the line is one of its `lines`. <!-- probe: git grep -cE "HierarchyState\.of\(" -- promptpotter == 1 --> <!-- probe: git grep -cE "RunStatus\.of\(" -- promptpotter == 2 --> The listing serves `attached` and no clock, so it answers 304 between writes.
- **One listing read** over every lifecycle; the sidebar filter is layout over `facts.lifecycle`. <!-- probe: git grep -cE "read\(.hierarchy.," -- webapp/*.ts* == 1 -->
- **The genealogy is the same entry, read deep** (`GET /hierarchy/{address}`), no second route and no client fold of genealogy: a spine is the served `main_line`, a withdrawal the served `rests_on`, each keyed by address. <!-- probe: git grep -cE "\}/tree" -- promptpotter/presentation == 0 --> A cycle's chronology is its STEPS (`GET /hierarchy/{cycle}/@`), never `children`.

## The chat thread — rendered, never authored

**Everything the Potter does is one generic `step`**; a new `ProjectionKind` reads into it, never a new item kind. Only message items are client-authored; an ENDED run freezes served values into a `run` item.

## State reset on prop change

When an identity prop changes, reset in the render phase (`if (key !== prevKey) { … }`), **never in a `useEffect`**, which paints one stale frame. View memory is the keyed store (`lib/state/view-state.ts`): per subject address, ids, flags and UI keys, never a measurement or a mask; a display preference is a field of its device scope.

## Testing posture

**A vitest fact is admitted by [`../tests/CLAUDE.md`](../tests/CLAUDE.md) § When a test exists, as every test is.**
In the webapp that leaves two things:
- a silent, unrecoverable send: a wrong edit, mask, budget or payload in a command, or a second press filing twice;
- a number derived here that the operator decides on. Its first fix is to serve it (rung 2), after which the fact goes.

`tsc` over the generated contract holds every shape, and eslint's `no-restricted-syntax` refuses `?? 0` over `app/`, `components/` and `lib/` (a value not served is unknown, never 0: a Map counter's `.get(k) ?? 0` alone passes), and a broken view is found in use. There is no browser walk.
A look by eye runs the private screenshot harness, which uses the Playwright library directly.

The gate is `python scripts/gate.py --web`; its typecheck makes `strict` real (`vite build` checks no types). **Vitest runs two projects** (`vitest.config.ts`): `logic` (node) over `{lib,components}/**/__tests__/*.test.ts`, reader-side derivations and `lib/read-cache.ts` / `useRead`, and `dom` (jsdom, RTL) over `components/**/__tests__/*.test.tsx`, a component's own render. A case states the served fields it reads, typed by the generated contract. Smoke at `http://localhost:8001/`: as-is for **anon**, `PROMPTPOTTER_AUTH=off` for **authed + live** at zero spend, [`../dev/oidc-local/`](../dev/oidc-local/) for real OIDC.

## Build + run

**One build mode (`vite.config.ts`); no env switch adds a second.** A page's `index.html` holds only `#root` and its entry. **The page a host draws, `app/boxes/`, is one file**: its own build environment writes its script and styles into `out/boxes/index.html`, since its frame loads nothing beside it, so it mounts no `mount.tsx`, whose mark and head are loads. **Visual work: `npm run dev`** on :3000, proxying `/api/*` to :8001. Every npm script writes the served types first (`npm run types`), so `python` is the repo venv's: activate it, or `uv run --frozen --no-sync npm run <script>`.

**The gate checks no format**: eslint's rules are the only style `--web` holds, prettier is no dependency, and a chain reflows no line it does not own. <!-- probe: git grep -cE "prettier" -- webapp/package.json == 0 -->
