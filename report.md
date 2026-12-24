# lc1: done, four links on `arc/lc1`

Base `276af8ceb`; `origin/main` at Fri Dec 18 12:00:05 2026 +0100. Package, tests and webapp together: +51/−82.

1. **What the parent already gets right leaves potter's prompts** (`85b9480f`): closed. `offline_run.py --optimizer potter`, trial patch alone against the cleaned tree: 2119 request files each, 0 differ. Package +16/−70 (Python +9/−57).
2. **Small tasks with unwritten rules** (`6efd68be`): `1f137a8d0` applied without conflict; it edits `docs/specs/roadmap.md` (4 lines), as ordered. Package +2/−1.
   - The generator rewrites the same bytes, and every `promptpotter-self` member opens.
   - Price line: it already covers the whole run at this base, so no edit. Previews (offline world, empty archive): debug $0.25, 21 inner runs, ~4,200 cells; screen $2.50, 159, 260,760; confirm $5.00, 144, 311,040.
   - Generator tie NOT added to the gate: 2.61–2.65 s idle over three runs, above your 2 s.
   - SKILL.md says whose rows may be read; the justlogic README has the seed-7 line.
3. **A laid `max_price` bounds the hold** (`779fac04`): closed. Package +25/−3: one connector field, one helper. Probe on `node_figures`, listing prices back-solved to reach $0.0208 (your 14-minute run was not re-run):

   | Case | Base | Tip |
   |---|---|---|
   | no cap · cap dearer than the listing | $0.020800 | $0.020800 |
   | capped on OpenRouter (billed $0.000006) | $0.020800 | $0.000592 |
   | prompt side capped alone | $0.020800 | $0.014891 |
   | provider that ignores the cap (Groq) · connector declaring none | $0.020800 | $0.020800 |

4. **Measurements** (`fd2019e6`): `benchmarks.md`, `structured-output.md`. +18/−8.

**Tests:** none added, none deleted; `test_lines` 16784 → 16784, `test_facts` 229 → 229. Holdout untouched. LEAN: net −31.

**Gate:** `--changed` green per commit (link 1 after its generated file was remade); `--only offline-run` green; full gate `--py --web --against 276af8ceb`: 32 checks, `equals-main` alone red.
- Moved: potter's legs, the `controlled*` legs, `nested/potter`. The `capo` and `gepa` arms of a comparison show moved requests, their derived files unmoved. L4 legs also move decisions, since their origin is potter's prompt.
- `--only equals-main --against 85b9480f` (link 1): every leg UNMOVED, so links 2–4 move nothing.
- **No leg shows link 3's hold:** none lays a cap. The probe is its only proof.

**Digests:** `treatment:potter` d8263a12460ffb26 → 2e83c4253b51ab58, `estimator` 62b2e7a861cce7bc → 2309a121f68d2d37, both link 1's; the other four equal. Potter's banked origins are void.

**Decided in-run:** the cap counts only where the connector names the provider (`Connector.price_capped_on`; TermNorm: OpenRouter alone) and the node reads `max_price`.

## Rows to file
- **The small tasks' generator is tied to no gate check.** `research/datasets/unwritten-rules/generate.py` takes 2.6 s, most of it rejection-sampling rows, so a hand edit of a generated file stays green. Closes when it runs under 2 s and joins the `generated` family.
- **No offline leg lays a `max_price`**, so a hold that stops reading it stays green. Closes with a leg knob (a holdout change, briefed apart).

## CHANGELOG appendix
- Remove from [Unreleased], no longer true: "Potter now sees which kinds of answer a prompt gets right…" and "Potter remembers how a candidate lost…" (lines 129, 130).
- Add: "**A `max_price` on an OpenRouter node now also bounds what a sample is held at**, so a run with a small budget sends more samples at once."
