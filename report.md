# rv1: the money and the starts of the joined tree

Base `276af8c`. Tip `wip/ln27` = `39c8f0c` (`arc/ln27` did not exist at the start). Four findings: two serious, two minor.
Everything ran offline, in the world of `scripts/offline_world.py`; nothing was paid. "Base" below means the same script on `276af8c`.

## 1. A web account cannot start a comparison under a dollar cap (serious)

Anyone on an allowance that names dollars and tokens, which the default one does ($0.30 / 5,000,000), presses Start on two
roots with a dollar cap and is refused for money "held by your running campaigns", with nothing running. A higher allowance
does not help ($5 / 5,000,000 is refused alike); a second token cap or an allowance without tokens does.

- **New since the base**, where both roots start. v0.9.2 has neither the function nor `run_roots`; not run there.
- Proof: a fresh signed-in account, `POST /api/v1/start-preview` and `/commands/mint-campaign`, `roots: [a, b]`,
  `budget: {usd: 0.05, rounds: 0}`. The embedded start (`run_roots`) says the same. One root starts.

```
/start-preview  200 refusal host_allowance_exhausted
/mint-campaign  422 host_allowance_exhausted: $0.00 / 0 tokens drawn of $0.300 / 5,000,000 tokens;
  $0.0600 / inf tokens held by your running campaigns, so nothing is left for this launch's termnorm cells
base: /start-preview 200, no refusal; run_roots ran both roots
```

- **ROOT** `promptpotter/domain/money_admit.py::AccountWallet.past`: what a launch asked beside this one will hold. `_reserve`
  names no tokens under a dollar cap, because it holds none; `.as_amount` then reads the unnamed axis as infinite. It
  should say what the book says once that launch is filed (`Money.kept`): an axis a reserve does not name holds nothing.

## 2. A fork or rewind that names a higher cap beside a live run lets the campaign spend past that cap (serious)

Someone with a run going rewinds or forks another line and names a higher cap for it. The live run gets the whole raised
cap and the fork gets the raise again, so the two may spend the raise twice. The engine's own refusal sends people here:
"Pause one, or start the run with a higher ceiling named."

- **Base and v0.9.2 do it too.** It counts here because the tip rewrote this division (`ace8ef37a`), and `CHANGELOG.md` now
  says "A changed campaign ceiling is shared out once among its running cycles". That sentence is untrue for this start.
- It breaks the user's own cap only: the host's allowance still refused the second fork where the two passed it.
- Proof from the terminal, two processes, cells at $0.001, $0.0944 spent before:

```
resume --rewind 1 --max-usd 0.14436      (running)
resume --rewind 1 --max-usd 0.17436      (started beside it)
HALTED · the cycle's $0.0800 share counted $0.0806
HALTED · the cycle's $0.0300 share counted $0.0301
book total usd 0.20506, ceiling 0.17436      base: the same to the cent
```

  Through the `fork_cycle` door, caps 0.05 then 0.08: tip and base spent $0.1113, v0.9.2 $0.1111, against $0.08.
- **ROOT** `promptpotter/domain/money_admit.py::admit`: a fork is admitted before its cycle is cut, so `reshare` moves the
  ceiling with no line for the fork and gives all of it to the live cycles. When the fork lands, the ceiling no longer moves,
  so the live claim stands and the fork's share is added to it. One act should own a named ceiling and the shares under
  it: the move is filed with the pending line counted in the division, or not before that line lands.

## 3. A run stopped by its cap prints a command that does not run (minor)

Everyone whose run ends on its cap reads the line `resume --max-usd`, copies it, and gets a usage error.

- **New since the base**, which printed `set-limits --max-usd <the cap the stop names, or more>`; `resume`. v0.9.2 prints a
  placeholder too. A bare resume's refusal prints `set-limits --max-usd`, which fails alike; the base's `set-limits` failed too.

```
cli:  `resume --max-usd`
$ promptpotter resume --max-usd      ->  exit 2, argument --max-usd: expected one argument
```

- **ROOT** `promptpotter/domain/phases.py::STOP_REASON_INFO`, the acts of `SPEND_BUDGET` and `TOKEN_BUDGET`: an act that names
  a field to fill states what goes in it, as the base's `value=` did.

## 4. A laid `max_price` holds a cell below what it can cost where the host charges for cache writes (minor)

Someone who lays `max_price` on an OpenRouter node, on a host whose cache-write price is above its prompt price, has each
such cell held too low, so a run near its cap can bill past it by the difference (19 % of the bill below).

- **New since the base** (`818ea4513`), which held the dearest price. No shipped dataset lays a cap.
- Proof: `_attempt_bound` on a listed host at $1 prompt, $1.25 cache write, $5 completion, cap `{prompt: 1, completion: 5}`:

```
no cap   held $0.013640
capped   held $0.011012      the same call, its prompt written to the cache, at the listed prices: $0.013640
```

- Rests on OpenRouter comparing `max_price.prompt` with the prompt price alone; that was not asked of OpenRouter.
- **ROOT** `promptpotter/application/scoring/sample_measurement.py::_attempt_bound`: it lowers `tier.input`, which already is
  the dearer of prompt and cache write (`pricing.py::_rate`), to a cap on the prompt price. The cap bounds the price it
  names; the surcharges (cache write, and reasoning on the completion side) stay as listed. The sentence at
  `Connector.price_capped_on`, "the cell is held at no more", is untrue until then.

## Claims tested and true

- The cap a stop names does let a resume run one more cell (three cell prices that do not divide evenly).
- `set-limits --max-usd X`, then `resume`, with nothing live: the run gets X.
- Killed at the claim, after the provider's answer, after the settle, after the usage line, or inside a grader's send, then
  resumed: no open account hold, no unreleased job, output as at the base.
- Billed more than the hold, nothing, no measured cost, or by an unlisted host: tip and base agree, and the books match.
- Raises, lowers, lifts, forks, resumes and pauses at random moments (three seeds): no stuck run, no hold left, finding 2 alone.
- Graders beside cells under one cap: billed = books = served, and the stop comes at the cap.
- Self-optimization at $0.03 and $0.055: the inner runs stop inside the outer's cap, and the outer names the inner that stopped.
- An allowance raised, lowered or set to zero mid-run: the running run keeps its share, the wallet shows the new face at once.
- No key: preview, embedded start and page say `no_api_key` and file no job (the base's page took the start); the terminal says it.
- A wrong key: the run starts and stops as `key_rejected`, with what its cells cost on the book, as at the base.
- Preview and start gave the same refusal in every pair I pressed.
- `--config`, `--set`, `--task-*` on a file: a refused set is stated again whole, quoted for a path with a space; a kept
  check-in's printed line starts once its columns are filled in.
- A root of a comparison has no ceiling line on the book, yet its declared cap binds its later forks and resumes.

## Seen, not proven

- Killed between a replay's usage line and its price: that cell's "incurred" stays out for good ($0.09336 for $0.09436). Proven,
  but the same at the base, and no bill is touched.
- A root of a two-root comparison under a $0.06 cap: its campaign's book reads $0.06216 after a fork. The base does it too; I
  did not find which spend the "search incurred" meter leaves out.
- `_price_cap` ignores a price laid as text (`"1"`), so that cap lowers no hold. That errs on the safe side.

## Not read

- The webapp's own code (its requests were pressed, no page was drawn), `connectors/n8n`, Harbor and a live DSPy or
  DB-LLM-Bench cell, `bench.py`, the layer folds, and Windows' half of `store/io.py`.
- What a comparison calls the adopted one was read in fx1's report only, not tested.
- Not driven: a cap moved during a self-optimization run, and an account with its own keys beside the host's.
