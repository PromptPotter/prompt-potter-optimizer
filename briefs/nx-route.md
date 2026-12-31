# nx-route: a model is named, never its host

Base: `origin/base/roots85` (fd3a80d6, one commit over `base/roots84`: a default host by seat and a session name; you replace its first half). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `promptpotter/infrastructure/llm/CLAUDE.md`. Work on `arc/nx-route`. It goes into the release: small, clean, no second mechanism.

**The operator's word (2026-12-31).** "I don't want to mess with provider. I just want to say OpenRouter, this model. And then the cheapest one should be served, as long as it's not super much slower than the default. … we're not using Nitro because Nitro could significantly deviate with a price suddenly. But if it's really desired, we should be able to select Nitro, if the user explicitly says so, even if it costs 2 or 3 times."

**Measured today, before this brief** (DeepSeek V4.1 flash, twelve finished prompts of 1,900 tokens, 1,200 rows, each prompt one `session_id`; right in 100, USD per 1,000 answers):

| what the request says | right | price | middle second |
|---|---|---|---|
| nothing | 85.8 | 0.0475 | 0.52 |
| `:floor` | 84.8 | 0.0301 | 0.84 |
| `sort: price`, `preferred_min_throughput: 20` | 85.4 | 0.0133 | 0.86 |
| the same, and `max_price` near twice the cheapest host's | 85.8, 85.8, 85.3 | 0.0067, 0.0068, 0.0068 | 0.94 |
| a pinned host (today) | 86.0 | 0.0406 | 0.7 |

Hy4: nothing said 84.9 at 0.0209; with a session 85.0 at 0.0126; the fourth row's way 85.3 at 0.0130. OpenRouter picks at random by share, a session then stays on the host it drew, so without a price limit one prompt in twelve sat on a host at twenty times the price. The gateway's documentation: a sort is `price|throughput|latency`; `preferred_min_throughput` (tokens a second) puts a slow host last and never refuses; `max_price` ({prompt, completion}, USD per million) refuses a host above it; `provider.order` switches a session's stickiness off.

**Build.**
1. Every request through the gateway that names no host and no variant says: sort by price, slow hosts last, and a `max_price` at twice the cheapest listed host's (each of prompt and completion over the hosts that take the request's settings, the flat fee as today). One constant each, beside each other, with the table's reading in one line. The limit also bounds what admission holds: a hold today counts the dearest host. Where no listing was fetched, the request says the sort alone.
2. `:nitro` stays selectable and is a person's own choice: no sort, no twice-the-cheapest limit, today's ceiling. Another variant likewise. A `route_order` somebody writes into their own dataset stays as it is.
3. **The old way goes whole:** `Profile.default_route`, every row's hosts in `model_catalogue.yaml`, `registry.py::default_routes`, `pipeline_overlay.py::pinned_route` and `pin_default_routes`, `PipelineSchema.default_routes`, the pins in `finished_call`, their tests' rows and world rows, `gate-readings.md`'s trial entry. A comment in the catalogue that says a host answers a reply form badly stays only where it still steers something; if nothing reads it, it goes. L4's seats that name hosts for their own reading (`inner_route_order`) stay.
4. A reply form some hosts break (a list never closed, a skeleton): `require_parameters` is sent already. Say in the report what happens, in the code as it stands, when a host answers a schema call with a reply cut at its limit: resent where, at what price, how often. If it goes back to the same host, make it leave that host out (`provider.ignore`), and nothing more.
5. Any text a person reads that names a default host (page, terminal, docs, manual) says "OpenRouter's cheapest".

6. **The seed.** Found after this brief was first published: `require_parameters` with a `seed` in the body leaves out every host that lists none, and the two cheapest hosts of DeepSeek and the cheapest of Hy4 list none. Every optimizer call sends its draw's seed, every L4 cell its run's, so both paid the dearer host. A seed tells two draws of one request apart in the stored replies (`hash_call`), which stays; through a gateway it is not sent. Say what else read it off the wire.

**Must hold.** Other gateways and direct providers send what they send today. The stored answers' key: say what moves. The offline run sends the new body; new behaviour keys are expected, decisions are not. Package lines FALL.
**Report** (at most 35 lines): the body sent for a plain model, for `:nitro`, for a hand-written route; what went, by name; point 4's answer; size; what moved.
