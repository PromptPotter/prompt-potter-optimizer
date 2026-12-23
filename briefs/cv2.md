# cv2: the optimizer is told the solver's whole contract, and sees whole failures

You are chain **cv2**. Root **R27** (what potter's critique and L1 are shown is the round as measured, whole enough to act on), its second half: *the solver's prompt as it is sent, and a failing row as the solver met it.* Read `common.md`
and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `docs/concepts/dispatch-hub.md`, `docs/architecture.md` § 0, cv1's report (`git show origin/out/cv1-report:report.md`). This stub wins over all.

- **Model: Opus. BASE: `arc/ln13`** (its sha: `git ls-remote origin refs/heads/arc/ln13`): `git fetch origin arc/ln13 arc/cv1 && git checkout -B arc/cv2 origin/arc/ln13` (or FETCH_HEAD's sha).
- **First commit: join `arc/cv1` f522cbf10** (base 470f3ca17), its eight links as one commit, regenerated files left out. Known meeting: `panels.py::_answer_read`: keep lb1's `_READ_AS` table and cv1's `_run_said` and its `said`
  argument. **Push it at once as `wip/cv2-join`: lander ln14 takes that very commit.**
- **Where it comes from:** seven L4 inner runs on seven benchmarks (12-24), 84 proposals, 28 rounds; every count is off banked requests. Line numbers may have moved: find each by its def.

## Links, one commit each, most valuable first, `wip/cv2` after each
1. **The reply form is shown.** `layer_state.py::_r_rendered_prompt` says it shows the solver's prompt verbatim but reads only the parent's own fields: the reply form the evaluator lays on (`opt_search_point.py::reply_asked`) is missing,
   and nothing says so. 0 of 60 requests stated it, 52 of 60 spoke of "OUT OF FORM" replies, and 48 of 72 proposals outside arithmetic wrote a form of their own, some forbidding the very bold the solver is told to
   use. On one benchmark 71% of those arms' replies could not be read. Render it as a **held field**, in place, marked as fixed and not editable, for the critique, L1 and L2 alike. The critique template in potter's
   `pipeline.yaml` sends format misses to `instruction`: it says instead that the form is given, and an arm that restates or contradicts it loses by it. Is an edit that writes a competing form refusable without a word
   list? If there is no honest test, do not invent one.
2. **A failing row is whole.** `panels.py::_miss_row` cuts the query at `MISS_QUERY_CAP = 100` characters: 75 to 100% of inputs were cut on five of seven benchmarks. Show fewer rows, each whole up to the panel's share, instead of
   20 stubs; the budget stays the panel's, and the number of rows follows from it. A row longer than its share is cut at head and tail with the cut marked.
3. **What the parent gets right is shown beside what it misses.** Arms trade one answer class for another at a flat total, and the critique sees misses only. Over a closed label set: one line a class, truth against said, for the parent
   (rows, right, most common wrong answer), and for each tried arm the classes it gained and lost. Counts from filed grades alone; nothing where the set is open. The critique and L1 are asked what an edit must not lose.
4. **Memory says how an arm lost.** `panels.py::_edit_outcome`: how many rows it was read on, and how many of its replies were out of form. `validators.py::lost_ideas` / `REPEAT_VARIANT`: a repeat is refused only for an arm that lost on
   readable replies, and its idea is its delta **from its own parent** (cv1's filed row), not from the round's head; one refusal seen came from an arm that had lost by form alone. If the 0.70 word match is at chance
   (its own comment says so for one use), the refusal goes.
5. **A fork remembers what was paid for.** `escalation.py::rebase_request`: 2 of 2 L2 forks dropped 6 and 3 read arms from memory. The dropped rounds' arms stay in ALREADY TRIED, marked as standing off the line.
6. `schemas.py::priority_fix` is cut mid-sentence in 8 of 28 requests: cv1 put the change first; check that nothing is cut now, else make the bound and the ask agree.

- **Not yours:** the race (`rc1` made the first look 12 rows deep and in step), `pool_parent` and `next_parent` (levers: I test them as arms), the matcher (a competing form stays unread, on purpose).
- **No benchmark's word in any prompt.** These prompts serve every dataset: say nothing true of label sets alone where the set is open. State mean request size before and after on two legs; if a panel must give way, say which.
- **Keys:** potter's treatment and behaviour and the estimator's corpus move (accepted). capo, capo-pobb, gepa, levi must not, unless the shared def in link 1 is theirs too: does any of the four show its proposer the solver's prompt
  without the form? If so it is the same fault and is fixed there as well: name it.
- **Proof:** each link's panel before and after on one leg, short. Full gate `--py --web` against your first commit at the tip. Tests only by the repo's own rule. No paid call, no migration code, no xdist, no WSL gate,
  never `--no-verify`.
- **Push:** `wip/cv2`, then `arc/cv2`, `out/cv2-report`, under 100 lines.
