# rt-plain: the design of a plain prompt that needs no second program

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/connectors/CLAUDE.md`, `promptpotter/connectors/protocol.py`, `docs/operations/backend-integration.md`, `docs/decisions.md`, `docs/architecture.md` § 0.

**This chain designs; it builds nothing that lands.** Its report is the product. Try things on `wip/rt-plain` as you like.

**What the operator wants.** Today somebody with a table and one key must first set up TermNorm, a second program, to optimize one prompt with one model call. He says: yes, build it, "but make it VERY CLEAN. remember, in future I might have more connectors than just TermNorm, so it should be a check-in assignment. LLM-self by default." So: PromptPotter makes the call itself; which backend a campaign runs on is something the check-in assigns, like the model or the grading; the call PromptPotter makes itself is what is assigned where nothing else is said.

**What stands already, so nothing is invented beside it.**
- An upload's draft names its connector (`UploadBasis.connector`), a check-in edit may change it (`draft_patch.py`, `patch.connector`), and `connectors/__init__.py::upload_connector` picks the default: "the one built-in connector that serves uploads", which raises when there are two.
- Two connectors run inside the process today (`dspy_module.py`, `harbor.py`) by `Connector.in_process_run`.
- PromptPotter's own model calls have a client with prices, routes, holds and billing. A plain cell should go out by that same door, never by a second client.
- Six files under `assets/datasets` name the node `llm_only`, which TermNorm runs for them today (`_step_llm_only` in the public repository `runfish5/TermNorm-excel`, `backend-api/api/pipeline_steps.py`).

**History to answer for.** A connector of this kind shipped on 24 June (`54fd625db`) and left on 26 July (`589f524e0`): "a node name is not a backend", no dataset used it, and it repeated TermNorm's step. Read both commits. Your design must say why this time is different, or change until it is.

**Design it so that:**
1. There is ONE way to run a plain prompt in this product, not two that must be kept alike. Say what becomes of the datasets that name `llm_only` on TermNorm today, and of what TermNorm keeps for itself.
2. A third and a fourth connector need no edit outside their own module: how the check-in learns which connectors exist, what each can take, whether it is reachable, and what it says to the person in one sentence. Test it on paper with two invented connectors: a remote workflow with several steps, and a local model server.
3. The check-in assigns the backend by the same means as every other setting; the person sees it and can change it where the other settings stand, on every entry point (terminal, page, chat host, API, embedded Python).
4. Grading, prices, unknown bills, retries, deadlines, thinking levels, answer structure (`output_schema`, `answer_fields`), caching and the trace work as for any cell, without a case for this connector.
5. What goes: the TermNorm steps in the install guide for a newcomer, the "is the backend up" checks where no backend is, rows in the debt ledger and "old ways" in `docs/specs/backbone-v2.md` that wait on TermNorm, special cases. Count it in functions and lines, and what comes. A first guess was +200 lines; try to end level or below.
6. Does the same prompt with the same settings send byte for byte the same request as today's way? If not, name each difference, and whether banked answers of today keep their address.

**Three shapes at least,** each in a few lines with its price, and then one recommendation with its reason. Then the landings, smallest first, each good without the next. Then the walk of a newcomer, from an empty folder and one key to a finished run, press by press, before and after.

**Find what breaks it:** the hosted server (whose key pays, the free allowance, the offer list), L4's inner runs, a comparison of optimizers, a fork of an older campaign, `/potter-run`'s onboarding, the offline world the tests use (does it get simpler if it no longer has to pretend to be TermNorm?).

**Rules.** The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me". Edit no file with a script to get round a hook that refused you.
**Report:** at most 160 lines, plain words, the recommendation first.
