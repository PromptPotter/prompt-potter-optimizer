# nx-route: a model is named, never its host

Base `fd3a80d6` (`origin/base/roots85`). One commit on `arc/nx-route`. Full gate green (28 checks). No paid or live call was made: bodies are read off the code and the offline world.

**Bodies sent (`provider` field)**, probe listing with the cheapest taking host at 0.1 / 0.2 USD per million:
- Plain: `{sort: price, preferred_min_throughput: 20, max_price: {prompt: 0.2, completion: 0.4}, require_parameters: true}`. With no listing: the first two alone.
- `:nitro` (any variant): `{max_price: <dearest listed host>, require_parameters: true}`.
- Hand-written route: `{order: [b, a], allow_fallbacks: false, max_price: <dearest of them>, require_parameters: true}`, as before.
- Groq and OpenAI: unchanged.

**Gone:** `Profile.default_route`, every catalogue host and the host comments, `registry.py::default_routes`, `pinned_route`, `pin_default_routes`, `PipelineSchema.default_routes`, the pin in `finished_call`, `checkin_call`, the world's pinned hosts, the pin rows of `test_search_point.py`, the `gate-readings.md` trial. `inner_route_order` stays.

**Point 4.** A schema reply cut at its limit is resent once, whole, in `_climb_retry_ladder`, at full price; a complete but malformed one gets a repair turn, then that same re-ask. With a session it could return to the same host. The re-ask now sends `provider.ignore` with that host's listed tags, only where another listed host takes the call.

**Size.** `package_lines` 104034 → 104032, functions 6524 → 6523, types equal; tests 9771 → 9729 lines, 487 → 486 functions; scripts 8091 → 8085. The package fell by only two lines: the limit costs about what the pins freed.

**Moved.** Offline decisions: none, only `route_order` leaves the params. Requests, all behaviour keys, all L4 digests (estimator, five treatments) and the landing key moved. Stored answers filed under a default host are asked anew; answers under no route or a hand-written one keep their key.

**Decided in-run**
- The hold is taken at the limit sent, so it covers a price risen since the list. Where all hosts cost alike it is twice the old hold.
- Where no one host is within twice both cheapest prices (one cheap to read, another to write), the old ceiling is sent with the sort.
- The limit reads each host's price for a short prompt; a host dearer on long ones is held at that price.

**To know before landing**
- `:nitro` models were silently pinned before (gpt-oss to CoreWeave). They now really go to Nitro: `justlogic` d234 and the research sets naming `:nitro` will cost more.
- If the cheapest host is down and none other is within twice its price, the call waits or fails.
- DB-LLM-Bench sends the sort without `max_price`: its config is built with no listing in hand; its hold stays at the dearest host. TermNorm and DSPy programs build their own requests: unchanged.
