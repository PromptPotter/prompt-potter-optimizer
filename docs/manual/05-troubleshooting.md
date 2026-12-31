# Troubleshooting

Symptom-first reference. Each entry: what you see → why it happens → what to try.

---

## A provider returns 429 "rate limit"

**What you see:** The campaign crawls and the readout prints `⚠ rate-limited · <provider> …`, or it stops as **Provider rate-limited**.

**Why:** The model provider is refusing sends — your key's tier, or a shared upstream host on OpenRouter. PromptPotter waits, sends fewer at once, and stops only on a quota no wait outlasts, or once throttled past the time that line names.

**What to try:**
- Wait, then `python -m promptpotter resume`. Nothing is lost.
- Use your own key with that provider.
- Where PromptPotter calls the model itself (a plain prompt, Harbor, DB-LLM-Bench), OpenRouter's cheapest host answers. Name another in the node's config (`route_order`), or write the model as `<model>:nitro` for the fastest one, which may cost several times as much. TermNorm never sends `route_order`, so there it picks no host; `max_price` in the node's config (`{prompt: …, completion: …}`, dollars a million tokens) keeps out every host that costs more.
- Upgrade to a paid tier.

---

## Backend connection refused

**What you see:** The launch is refused with `Backend '<name>' at <url> is not reachable`, or a running campaign stops as **Backend unreachable**.

**Why:** The dataset names a backend of its own (`pipeline.connector`), and that service isn't running, or isn't reachable at the URL you configured.

**What to try:**
- Check the backend is up: `curl http://127.0.0.1:8000/status` (substitute your URL).
- If running a local TermNorm backend, start it in its own terminal first.
- Check `.env`'s `TERMNORM_ENDPOINTS` names it under the dataset's `pipeline.endpoint`.
- Then `python -m promptpotter resume`: the samples it missed are measured on resume.

---

## A round's new version is refused

**What you see:** `never measured; refused before a cell`, under a `⚠` line that names the reason.

**Why:** The optimizer wrote a setting outside its allowed values, or a text that was unchanged, too long, or missing a `{{name}}` the prompt needs. It is caught before any call to your model.

**What to try:** It usually clears within 1–2 rounds: the next request is told the reason. If a setting is refused again and again, its allowed values may be wrong on the backend's side.

---

## Degradation warnings on many candidates

**What you see:** `✂ broken (degradation)` lines appear often. Candidates are being eliminated and the campaign advances slowly.

**Why:** The pipeline itself is returning broken results for a region of configurations — not an optimizer issue.

**What to try:** Read the `{node}:{code}` at the end of each `✂ broken` line.
- `reasoning_budget_exhausted` or `output_truncated` — the model ran out of output tokens. Raise the node's `max_tokens`.
- `reasoning_only_response` — the model stopped after reasoning without answering. Pick a different model or provider for the node.
- `empty_response` — nothing came back on that share of rows, often an overloaded model; a single empty row is a miss, never a cut. Pick a different model or provider for the node.

---

## The run ended after one or two rounds

**What you see:** `Optimizer out of moves: no unread question is left`, or `Nothing kept` with "no unread question is left" in brackets.

**Why:** Every round compares on rows no version was asked before, and your table has no more of them ([which of your rows are read](03-first-campaign.md#which-of-your-rows-are-read)). The first round is where most of the gain is, so a short run is no failed one.

**What to try:** Add rows and start a new run.

---

## Missing dependency on import

**What you see:** `ImportError`, or a message naming an extra such as `[excel]`.

**Why:** The core install is intentionally minimal. Optional features live under extras.

**What to try:**
- Install `[all]` if you haven't: `pip install "promptpotter[all]"`.
- Or install just the extra the message names.

Next: the reference folders, indexed in [`../README.md`](../README.md).
