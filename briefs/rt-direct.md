# rt-direct: PromptPotter sends a plain prompt itself

Base: `7b54ea72f8` on `origin/base/roots38`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `promptpotter/connectors/CLAUDE.md`, `infrastructure/llm/` (the client, `wallet.py`, `registry.py`), `docs/architecture.md` §0.5, `tests/CLAUDE.md`, and whole: `git show origin/out/rt-plain-report:report.md`, the design this builds. Its trial is `origin/wip/rt-plain`: take what is good, not as it lies.

**The operator's yes, 28 December:** plain prompts run without a second program, PromptPotter's own call is the default, "but make it very clean: in future there may be more connectors than TermNorm, so it should be a check-in assignment". So `direct` is a connector like any other: no `if direct` anywhere outside its module, and nothing in the engine that a third and fourth connector could not use too.

**Settled for you.** `require_parameters` is sent by our client whenever a structure is sent, the optimizer's calls included. A row too long for the model is one miss with a verdict of its own, never a dropped prompt, never a halted run. **Changed 16:25, measured:** the structure's text copy at the end of the system prompt IS sent, in TermNorm's words (field order, descriptions, label lists), rendered in one function. Without it one shipped model fell from 92% to 27% right on a short prompt that did not explain its labels, and answers grew up to three times longer. Whose key pays on a hosted server: as the wallet's one rule says today for the host's cells; change nothing there.

**Three landings, one commit each, good without the next:**
1. **The two shared fixes**, wrong for any connector that calls in process: a reply that never parses keeps its price; a prompt longer than the model reads gets its verdict.
2. **`direct`, named once in `defaults.yaml`,** for uploads and for every definition with a plain node that names no other. `upload_connector()` goes. The eight definitions lose their connector and observation lines, `termnorm.py` its plain parts. The offline world: imitate one remote backend still, so TermNorm's own path stays tested. `tests/journeys/`, `served_leg.py::INVARIANTS` and the `Leg` rows of `offline_run.py` are not yours to edit: name in the report each line there that has to change and to what.
3. **The check-in assigns it.** A connector says one sentence about itself (`says`) and what it takes. The draft lists the choices, every entry point can pick one, a wrong name is refused with the right ones. On the page: a select beside "Mode", drawn as the selects beside it, and the dead "Other backends" block goes. Pictures before and after, desk and phone.

**Also state:** the exact request as sent, in one place a reader can ask for (address, the key variable's name, the body). A later chain files it with the winner; build no field for it now, but shape the call so that it is one value.

**Size.** The trial ended 110 lines larger. Bring that down: every rule in `direct.py` that the client already holds goes. Say what remains and why.
**Proof.** A CSV nobody prepared, with one key and nothing else configured, runs to its end offline. Potter's and capo's requests to the optimizer's model are unchanged but for `require_parameters`; name each key that moves. The newcomer docs lose every step that is no longer needed.

**Rules.** No line in `CHANGELOG.md`. A size count that rises is stated in the commit's body, as the check prints it. TermNorm's repository is not touched. No paid call. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 90 lines.
