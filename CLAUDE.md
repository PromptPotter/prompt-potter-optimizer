# CLAUDE.md

> [`docs/architecture.md`](docs/architecture.md) §0 + §0.5 is the contract every PR measures against.

PromptPotter is **LLM-driven program evolution** for prompts and pipeline params. The bench runs
optimizers and is not one; backends are pluggable and read-only — node tunables ride the per-call
overlay ([`promptpotter/assets/datasets/CLAUDE.md`](promptpotter/assets/datasets/CLAUDE.md) § Sole route).
**Honest traces** (architecture §0): every number is what was measured or billed; the unobserved is
unknown, never a zero, default or bound — measure every rule against it first.

- **The default operating context is the cloud team deployment** ([`deploy-linux/`](deploy-linux/)), not a local box.
- **Every run OPTIMIZES or COMPARES** ([`docs/decisions.md`](docs/decisions.md) § 0009); ask which before touching a mechanism that reads past the run.
- **Origin = campaign root = C0**; an individual's **parent** is what it was mutated from; never "baseline".
- **Fitness is formula- and mode-relative, and the backend serves every score** (architecture §0.5). **Name the column before you quote a number** ([`verdict-resolution.md`](docs/methods/verdict-resolution.md) § Reading a round).
- **The archive is filed by the dataset a row measured, never the campaign that paid** ([`store/CLAUDE.md`](promptpotter/infrastructure/store/CLAUDE.md) § The archive is not scoped by campaign).

Each layer's `CLAUDE.md` auto-loads by directory, and the skills (`/potter-run`, `/potter-self`, `/potter-box`, `/potter-release`) list themselves. Load beside them: a run's `cycles/{cycle_id}/readout.log` and [`persistence-and-state.md`](docs/operations/persistence-and-state.md) for a run; [`l4.md`](docs/concepts/l4.md) for L4; [`datasets.md`](docs/operations/datasets.md) for a dataset; [`conventions.md`](docs/developer/conventions.md) for engine code, [`tests/CLAUDE.md`](tests/CLAUDE.md) before a test; [`offline-run.md`](docs/developer/offline-run.md) for "does my change move what the loop decides?"; [`access-model.md`](docs/operations/access-model.md) for access.

## Non-negotiables

- **No backward compatibility, in code or run data.** Delete on sight, no ask, no TODO: shims, fallback chains, breadcrumb comments, a second mechanism beside the canonical one. Consolidate small duplications on sight; a change that could ride an existing channel does. The code reads one shape.
- **No data is ever migrated** (operator, 2026-12-23): a root another landing key wrote lands where every file of it loads, and run data that does not refuses it until `land-data --reset`, on the operator's word, drops the run data and keeps the accounts ([`docs/decisions.md`](docs/decisions.md) § 0011). Normally no upgrade guide is written either: the release note's Breaking names what changed, and whoever upgrades makes the few edits with their own AI. Where the code is going: [`docs/specs/backbone-v2.md`](docs/specs/backbone-v2.md).
- <root-fix>**Ship the root, never the patch.** A fix that compensates for what an upstream layer should make true belongs upstream: a join or fallback over an upstream wrongness, a relabel over a mixed concept, a field no one reads, a helper beside the mechanism, a callable or flag passed so a caller steers what the callee should own. A fix at N sites means the model has the wrong shape. Size never defers the root: "multi-arc" and "touches N modules" are no reason to keep a bridge, and the patch is never offered as an option. Only the root's fallout may wait, filed in `docs/specs/code-debt-cleanup.md`.</root-fix>
- <entry-point-parity>**Five entry points — CLI, `/potter-run`, `application/embedded_run.py`, REST API, webapp — share one orchestration layer.** A capability or a changed decision reaches all five on an existing channel; parity is part of done. A rule spelled twice across adapters moves down into `application/`. Carve-out: CLI-only verbs.</entry-point-parity>
- **Names are distinct and self-describing.** Grep for collisions; a second word for a thing the repo already names is a deletion; a name that stopped describing its contents is renamed with its doc and `CLAUDE.md` row in the same commit.
- **Never `git commit` or `git push` unless the operator says so**; a commit ask is not a push ask. Also asked: `delete-answers --apply`, and any change to the live box (reading it is free).
- **Spend.** `CLAUDE.local.md` (gitignored) picks the autonomy mode: **careful** (default) runs verification up to ~$0.30 unasked and asks above it or for anything minting a cycle (`new` / `resume` / `promptpotter-self`); **operator** (`autonomy: operator` + `daily_spend_cap_usd`) launches, resumes, pauses and relaunches up to the day's cap, starts needed services, reporting each command and its cost. <one-budget>A limit on one budget axis binds all of them, both directions: price a proposal in every axis; trading one for another is an increase, asked for. When the budget binds, get more from measurements already paid for.</one-budget>

## Vocabulary

"node", never service/building-block · **"optimizer prompt"** (`OptSearchPoint`) vs **"target prompt"** (`JobSearchPoint`), never "meta-prompt" · L4 is **outer/inner** and **self-optimization**, never "meta" · **"run init" / INIT**, never "bootstrap" (except machine provisioning and DSPy `BootstrapFewShot`) · evolutionary framing: generation, population, fitness, mutation, selection, individual · **"check-in"** is the resolver-and-gates process, **"draft"** its object (`DraftFile`) · in code a bare `campaign` is one root's tree, `campaign_id` its address and `label` its own words; the name roots are filed under is **`campaign_name`**, `into` where an act joins it, never the name of a `campaign_id`. The banned words: [`conventions.md`](docs/developer/conventions.md) § Naming.

## Working

- <root-sequencing>**A chain runs only to close a named root of the end state** (operator, 2026-12-11): one root, its whole file set, every row it dissolves; state all three before dispatching, or plan instead. "Moves no key", "overlaps no file" and "a slot is free" order roots among themselves and never justify a chain: an empty slot beats an off-root chain. A smell one edit closes in a file the chain owns is fixed there, never filed; a new ledger row names its root; a landing that spawns a row is not done. Progress is open roots, not rows.</root-sequencing>
- **Before adding a concept** (class, projection, injection, prompt, field, file): reuse first — the ledger, potter's `PANELS`, `optimizer_state`, the dispatch hub; it maps to a §0 bucket; its facts land on disk; **a state the system can enter but not report is the costliest bug here** — ask what derives it.
- <situational-awareness>**Read every file critically.** A shape that feels wrong — a global standing in for a keyed subject, a flag keeping two concepts apart, two doors into one state, a workaround comment, an error swallowed into a log — gets one line in the reply and, if more than one edit closes it and the file is not the chain's own, a row under its root in [`code-debt-cleanup.md`](docs/specs/code-debt-cleanup.md). Propose; never widen the diff past the root.</situational-awareness>
- **A slow or costly LLM call is fixed by a tighter prompt**, not a timeout, cap or provider (rails, not the fix); length is a quality tax; attribute one real payload by block first.
- **Supervise every run actively, never fire-and-wait** (3-minute checks first). The file tree is the dashboard; the read verbs whose answer is in no file are `evidence`, `cycles`, `machine-status`, `trail`. **Print every `python -m promptpotter …` command you invoke, verbatim, beside its result.**
- **An arc owns its files**: arcs that run together touch disjoint files or name the one they share; overlapping arcs run as a chain ([`refactor-arcs.md`](docs/developer/refactor-arcs.md)).
- A count of `scripts/complexity_ledger.py` (hand-written lines, functions, types, wrong-way imports) rises past the tree the work left main at only by a line of a commit's body, `Size: package_lines +240, because …`; a "refactor" raises none.
- Fewest dependencies: stdlib or a small helper first; core is the engine, a surface is an extra ([`docs/decisions.md`](docs/decisions.md) § 0006).

## Commands

```bash
# `python` = the repo venv (.venv/Scripts/python.exe | .venv/bin/python); bare python refuses at import.
python scripts/gate.py                       # every CI check in the locked env (builds .venv first); --py / --web / --only NAME / --changed
python scripts/gate.py --release             # before a release: npm advisories + open Dependabot alerts
git config core.hooksPath .githooks          # once per clone
python -m promptpotter new <name>            # fresh campaign from promptpotter/assets/datasets/<name>/
python -m promptpotter resume                # Ctrl+C once pauses (exit 130), twice force-quits; --from N rewinds; --on-divergence fork
python -X utf8 -m uvicorn promptpotter.main:app --port 8001   # API + webapp; -X utf8 is load-bearing
```

## Pointers

- What closes next: [`roadmap.md`](docs/specs/roadmap.md) § Sequence. Pick-up work: [`code-debt-cleanup.md`](docs/specs/code-debt-cleanup.md).
- Design surface: `BRAND.md` in the site repo (`runfish5/promptpotter-web`); `webapp/app/styles/foundation/tokens.css` mirrors it.
- Compacting: keep the task and its closing check, every operator decision, paths touched, each measured number with its command, what is still owed.
