# rt-left: what last night's removals left standing goes too

Base: `98a3391fe1` on `origin/base/roots33`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, `docs/specs/backbone-v2.md`, `docs/developer/conventions.md`, `docs/concepts/dispatch-hub.md`, and the `CLAUDE.md` of each layer you touch.

**The root.** Between `c1b3cc6ec1` and the base, 82 commits took out about 92,000 lines and put many old ways under one new one: a job always runs a run that exists; what a call reads is one set out of one table; one brake on the model providers; one stored shape of the answer archive; one replay answers another formula; one served shape of a pipeline; every ranking winner is one filed decision; one send is one ask; a campaign keeps what it was made with. Law 3 of the backbone: the old way goes when the new one lands. Each landing was checked by itself; nobody has read the whole after the last twelve. What an earlier shape needed and the present one does not is what you look for:

- a parameter every caller gives the same value, a return value or a field nobody reads, a class with one user that only passes on, an error type nobody catches apart, a helper two landings each wrote in their own words;
- a second name for one thing, a name whose contents changed under it, a comment or docstring that tells of the shape before;
- two walks over the same records in one ask, a check made at two doors that the first already settles, a branch no input reaches any more;
- web app: a type, a style, a hook or a served field without a reader; served fields the page does not read and no document promises (`docs/developer/stable-api.md` says what is promised);
- a paragraph of the docs or of a `CLAUDE.md` that describes a mechanism now gone, or says a fact its owner says better.

Start from the diffs, one theme at a time (`git log --reverse c1b3cc6ec1..`, then `git show --stat`), then ask of each new shape: what did the old one need around it, and is that still there? A finder's list of names without a reader is a start, never proof: configuration, prompts, manifests, the served contract and packages of others reach names by string.

**Not yours:** `application/hierarchy_listing.py`, `infrastructure/store/read_model.py`, `application/jobs/admission.py` (another chain holds them): name what you see there in the report. The n8n connector with both its example files, the dbllmbench connector, the websearch-entity-profiling copy, DSPy, Harbor, Langfuse and MLflow stay. Nothing a user sees or types changes; no prompt of an optimizer changes by a character; no key in `behaviour_keys.json` moves.

**It must end well smaller than it began,** in lines and in forms, with nothing new beside. A find that needs a decision, or that would make a file longer, is not built: one line each in the report, by what a user or a reader would gain. If a whole mechanism could go because two others now cover it, that is worth more than fifty small lines: say so first, with the numbers, and build it if nothing a user has is lost.
**Proof.** The gate's checks, the offline comparison and the journeys as they stand, and for each theme the search that shows the name has no reader left. In the report: lines and forms before and after by theme, the three largest finds, and what you looked at and left alone, with why.
