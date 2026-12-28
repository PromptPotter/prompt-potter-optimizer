# rt-brake: one brake on the model providers, not two

Base: `9284cda4fb` on `origin/base/roots25`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, and the `CLAUDE.md` of each folder you edit.

Every model call passes two gates (`infrastructure/llm/openai_compat.py::_admitted_send`). `send_pacing.py::Backpressure` reacts: after a 429 it waits, halves how many calls run at once, then eases. `send_pacing.py::RateLimiter` predicts: it counts requests and tokens over the last 60 seconds and holds a call that would pass a cap. It works only where a cap is known: from the setting `RATE_LIMITS`, empty as shipped, or from two reply headers that OpenAI and Groq send. The operator has agreed that it goes, with what is lost: on Groq or OpenAI direct a run meets the limit, waits and goes on, where it slowed down ahead of it.

**Goes:** `RateLimiter`, `_Waiter`, `_TokenReservation`, `WindowSlot`, `window_slot`, `apply_discovered_caps`, `estimate_tokens`, `SendPacing` where only the pair needed it, the reply headers handed back for this gate alone (`rpm_header`), and `RATE_LIMITS` in settings, docs and `deploy-linux/`. A trial cut read +13 / −237 over 6 files.
**Stays:** `Backpressure`, per account and model; `raise_if_request_too_large`, which names a request over a provider's per-minute allowance from the provider's own refusal.
**Then look again:** does what is left of `send_pacing.py` still need its own shape beside `_admitted_send`?
**Prove** with a faked provider that answers 429 with and without `retry-after` at 30 calls a minute: a run of 300 calls finishes, how long it takes before and after, how many 429s it meets, and that no attempt is lost or billed twice. An install that still sets `RATE_LIMITS`: say what happens (refused by name or unread, as other retired settings are). `CHANGELOG.md` gets its line under Removed. No request, decision or behaviour key moves. One link.
