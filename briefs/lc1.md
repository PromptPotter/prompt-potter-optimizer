# lc1: the part no measurement carried leaves, the small tasks land, a laid price cap bounds the hold

You are chain **lc1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`release/next`): `git fetch -q origin release/next arc/ls1 && git checkout -B arc/lc1 276af8ceb`.
- Four links, one commit each, in this order. The next lander joins you with others: leave the CHANGELOG lines to your report's appendix.

## 1. "What the parent already gets right" leaves potter's two prompts

The owner's word, 2026-12-24. Measured on 15 datasets at 3 seeds, paired by dataset and seed, final score on unseen rows: a run WITHOUT this part ends 0.7 points lower (error over datasets 1.3), at the same cost (1.27 cents). No effect is shown, so it does not ship.
(The other part on trial, each failing row shown whole, is proven: without it a run ends 3.3 points lower, error 1.4. It stays untouched.)

- **What left in the measured trial is `briefs/lc1-trial.patch`** on the brief branch; it applies cleanly at your base (`git apply -3`). The panels and prompts a run sends after your link are, byte for byte, what that patch gives at your base: render both optimizer calls of an offline run under "patch alone" and under your cleaned
  tree and compare them. Then clean up what it left dead: `_class_lines`, `_replies_read`, `_classes_moved` and the `if b is not None` stub in `potter/dispatch/injections/panels.py`, `PotterView.closed_set` if nothing else reads it, the panel's row in `docs/concepts/dispatch-hub.md`, every sentence of a doc, of `potter/CLAUDE.md` and of a
  comment that tells of the class lines, of "read on N replies" or of "in form". `validators.py::repeat_variant` stays as it is: both sides of the trial had it.
- Potter's behaviour key moves; name the digests. No other prompt text moves.

## 2. The 39 small tasks for cheap self-optimization runs

`git cherry-pick 1f137a8d0` (`origin/arc/ls1`, built on an older tip). Conflicts come in `.claude/skills/potter-self/SKILL.md`, `docs/research/benchmarks.md` and `pyproject.toml`: both sides' facts stand. Then:
- `python research/datasets/unwritten-rules/generate.py` writes the same bytes; every member of `research/datasets/promptpotter-self/` resolves, and `--preview` of `debug`, `screen` and `confirm` opens. What the preview's line for the WHOLE run says on an empty archive (three or five digits of dollars beside a cap of
  $2.50) is no price a person can use: read how the line is built (`application/launch_price` and its l4 half) and, if one edit makes it say counts there as an unmeasured self-optimization start does since `3635fb7cb`, make it; else file it.
- **Nothing ties a set's written files to its `rows.py`.** The gate's `generated` family (`scripts/gate.py`) is where such a tie belongs: add the generator to the list that re-runs and compares, if that costs under two seconds; else say why not.
- `.claude/skills/potter-self/SKILL.md` has the supervisor read inner transcripts on every member, against the README's rule that the rows of `screen` and `confirm` stay unread: say there which member's rows may be read (`debug` alone, the six `house-*` sets).
- `family.yaml` no longer names the owner's 2026-08-02 ruling that left justlogic's `d234` at seed 7 out: the dataset is no longer seated, so the ruling's sentence goes into the dataset's own README, one line.

## 3. A laid price cap bounds what a cell is held at

A node's call may lay `max_price` ($ per million tokens in and out). TermNorm passes it to OpenRouter as `provider.max_price` with `require_parameters`, so no host dearer than it can serve that call, whatever the listing says; it does so on that provider alone. `application/scoring/sample_measurement.py::_attempt_bound` never reads it: it holds the
dearest listed host's price. Seen on a real run: $0.0208 held for a row that billed $0.000006, so the account's cap let 1 to 6 rows out at once where 16 were asked for, and a run took 14 minutes instead of three.
- The hold is, side by side, the lower of the host's ceiling and the laid cap, where the backend enforces the cap. Who knows that it is enforced is the connector, never the scorer: find the smallest place where that is said once (the node's spend bound, or the key's own row in the node's schema), as `input_bytes` is.
- Red then green on the real function, with the two numbers above. No shipped dataset lays the cap; the 39 tasks do. A cap laid on a provider that ignores it must not lower the hold: prove that too.

## 4. What was measured is written down

In `docs/research/benchmarks.md`, in the form its neighbours have, short:
- the two prompt parts' trials (the figures above; the solvers were Llama 3.1 8B and gpt-oss-20b at low effort);
- the search for the cheapest model that answers the rows of a self-optimization run: 18 setups, each on the same rows with a plain prompt and with one that tells the hidden rules; what counts is the gap between the two, squared, a dollar. DeepSeek V4.1 Flash 1214 at PrimaLabs, thinking off: gap 44.5 points, 0.60 cents a thousand rows, 33.0; at Relace
  0.60, 30.3; hy4-flash 27.8; hy4.1-flash 27.3; gpt-oss-20b low at Akash 0.87, 27.2; GLM 5.3 Flash low 24.9; qwen4-35b 19.3; gpt-oss-120b low 16.4; inkling-2-mini 16.0; gemma-4-26b 15.0; qwen3.7-flash 12.2; solar-mini-4-5 11.9; mistral-nemo 6.4; nemotron-3.5-lightning 5.5; Llama 3.1 8B 0.40, 1.6. A row dearer than about one cent a thousand cannot win. A
  host has to list `temperature` among its parameters before it may serve a cell: one that listed it nowhere answered a fixed seed differently;
- hosts that drop a model's thinking once a reply schema is asked for (Together with MiniMax, PrimaLabs with DeepSeek, Fireworks' spot tier with GLM in part) go beside what `docs/research/structured-output.md` already says of hosts.

- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--only offline-run` and then the full gate `--py --web --against 276af8ceb` once: link 1 moves potter's requests and what follows from them, link 3 moves holds (name the legs), nothing else moves.
- **Push** `wip/lc1` after every commit, `arc/lc1`, `out/lc1-report` (under 45 lines). No pull request, no paid call. The repository is public: nothing about a weakness of the released version. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
