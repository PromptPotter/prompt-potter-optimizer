# hb1: a hold is what the send can cost, and a full cap waits for its own calls

You are chain **hb1**. Root **R16** (one book; a hold is what the node's declared caps can spend). Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`) and R16 in `docs/specs/code-debt-cleanup.md`. This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`release/next`): `git fetch origin release/next && git checkout -B arc/hb1 81e7d346c`. Beside you: `ln18` joins six chains on this base (er1 and mc1 touched `scoring/{walk,replies,sample_measurement}.py`: read `origin/arc/mc1`), `sp3`, `bc1`, `gt1`, `st1`.
- **Seen on a paid L4 run, 12-24** (`promptpotter-self/debug`, cap $0.20): two seats side by side, each cell of about 200 input and 10 output tokens on Llama 3.1 8B. Every cell held **$0.0218 and 99,144 tokens** at the account; it cost about $0.00002. About ten calls out filled the cap; the next one was refused with $0.00015 billed, its seat stopped `spend_budget`,
  and that ended the whole outer run after $0.0048. The same bound makes a fresh home demand $10 and more a root before a comparison of three starts, and an L4 start's preview prints its cap at any geometry.

## Links, one commit each, `wip/hb1` after each
1. **The hold is the send's own size.** The prompt is known before it is sent: its input is counted from what goes out (with a margin that bounds a tokenizer from above), its output by the node's `max_tokens`, its price by the hosts that can answer it (a pinned `route_order` narrows them). Find what makes 99,144 out of 200 plus 1,536 and cut it at its source. A hold still never under-counts:
   say which bound you rest on, and what a backend that adds its own text does to it.
2. **A send that only waits for calls already out waits.** At an L4 seat the refusal came while $0.218 of holds were about to settle. R16β's rule 4 refuses there because a wait might wait on a sibling that waits on it. Cell holds settle by themselves and wait on nobody: a wait on those cannot be a circle. Draw that line in the rule itself; a run stops only when what is SETTLED leaves no room for the smallest next send.
3. **The preview prices an L4 panel**: seats, rounds, arms and rows at the hold's own expected price, as an estimate beside the cap, never the cap alone (`launching.py::start_preview`, `head_to_head_price.py`). If the archive knows a price it uses it.
- **Proof:** the offline world with the run above: two seats, cap $0.20, 20-row rounds, finishes; a really spent cap still stops it, naming the cap. Print the hold before and after for: a plain cell, an optimizer call, an L4 seat. Full gate `--py --web --against 81e7d346c`, every moved leg and key attributed. Tests only by the repo's own rule. No paid call, no migration code, no xdist, no WSL gate, never `--no-verify`.
  Edit with the Edit tool, never by scripts.
- **Push:** `wip/hb1`, `arc/hb1`, `out/hb1-report`, under 60 lines; ledger rows closed, CHANGELOG in the user's words.
