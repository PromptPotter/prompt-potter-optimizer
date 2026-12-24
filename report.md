# ar1: what the release left behind in the engine and its documents

Base `76013c8b8`; `origin/main` dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/ar1` = `cf5fa5641`, seven commits, 36 files, +110/-124 (net -14; `promptpotter/` net -5).

## Fixed (commit: what was false, and the change it traces to where a search found one)
- `adcd52c5d` (+18/-20): nine documents and one docstring had the election read θ, or the parent. The crown is the paired lift over the adopted (`2bbc3b927`).
- `ef0f79ec9` (+14/-12): the manual showed a scoreboard, round header, refused proposal and rate-limit line the readout no longer prints. Compared with the renderers.
- `8c86ba423` (+15/-16): moved or renamed things under their old names: the injection table (`20dd2d155`), framing, a projection's feed, the slot reply, the lens key, GEPA's re-score cells.
- `4cac72fa7` (+9/-9): rows join the ruler after the election; row order is by information, not the parent's misses; `rounds_to_separable` reads the adopted; four signal fields (`456d6985c`, `264340795`).
- `dc0877fe9` (+9/-10): eight comments and docstrings cited a symbol or caller that is gone (`becffa86f`, `e84844528`, `7a543e9fc`, `9ae90e4d3`).
- `2e919c463` (+6/-14): history told in `pyproject.toml` and `.env.example`; `pyproject.toml` parses to the same data.
- `cf5fa5641` (+40/-44): fourteen functions (its body says twelve, a miscount) took a parameter no caller sets, or all set alike. Each checked by an AST scan, then by grep.

Net lines by kind: false sentences and pointers -2, history -8, parameters -4.

## Proof
- `gate.py --py --web --against 76013c8b8` at the tip: 32 checks green, 30 of them unchanged since an earlier green on the same content; every leg UNMOVED. Each commit after the four document ones also had its own `gate.py --changed`; of the four, the first had it and the other three ran `doc-claims`.
- `--digests` equal to base, all six. `package_lines` 112112 -> 112107, `any_params` 30 -> 29, `test_lines` 16841 and `test_facts` 230 unmoved. No test added or deleted.

## Built, then dropped
- `f90dc3ec6` stays on `wip/ar1` alone; do not land it. It deleted `Estimand.DISCRIMINATION` (`domain/campaign_config.py`), which no knob declares. The tip gate failed: the member re-keys all five optimizers, so banked origins would be void. It can ride the next change that moves the keys anyway.

## Holds: true, but a judgment, a moved byte, or not my file
- `views/render/phase.py:136` says "not separated from the parent" and "covering its parent's cells"; the comparison is with the adopted. `render/candidate.py:62` labels it "parent" too. Moves `readout.log`.
- `domain/narration.py:621` says "win-opportunities first"; the order is by information.
- `read_params.py:297` `ReadParams.read_address` has no caller, while `application/CLAUDE.md:41` and `read_params.py:1161` say every read's address is printed by it. Either the printing or the property goes.
- `shared/identity.py:154` `SYSTEM_PRINCIPAL` is read by tests alone.
- `infrastructure/llm/base.py`, `LLMResponse.reasoning`: "no code reader is by design", yet `connectors/harbor.py:1125` reads it.
- `connectors/harbor.py:1264` and `scoring/sample_measurement.py:722`: comments to re-read, both on the leave-alone list.
- Left as named constants: `verify_id_token(leeway_s)`, `ensure_model_capabilities(max_age_days)`, `earned_blocks_for(per_field_cap)`. Potter's panel parameters sit in keyed sources.
- For ar2: `webapp/components/candidates/FitnessRankSummary.tsx:15` "elected on θ"; `.claude/skills/potter-self/SKILL.md:49,69` "matched-parent" and `election.fit`.

Rows closed: none. Rows to file: none; the holds above are for the lander to place.
