# je1: what the second look at the joined engine, doors and documents found

You are chain **je1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `17b139f02e2a503c3ec10a91edec21b0e09de8f0`** (`origin/release/next`): `git checkout -B arc/je1 17b139f02`.
- The release candidate was read again after its review fixes were joined. These are the places where a fix stopped short. Each was shown by a script on the real code; rebuild the smallest one, see it red, close it at its root, see it
  green. One finding one commit. `wave-9.md`'s owner list does not bind you; the storage chain, the graders' chain and four clean-up chains land beside you, so touch only the defs a finding needs and name them in the report.

1. **The race and the start door read one name's range from two places.** The door takes it from the campaign's table; the race builds its ranges from the evaluator's parts alone (`scoring/formula/compiler.py::_field_folded`). So a
   name with a closed value set that is no evaluator part (`degraded`, `errored`, `cached` on every campaign; a connector's yes/no reward) passes the door and is unbounded in the race: `p_best(fitness - degraded, over=entrants)` is
   accepted and then never cuts any arm, with nothing saying so. Root: one range for both. If a race text can still go unread, the round files that it did.
2. **CAPO under `arm_gate: author` accepts its shipped `rows=initial` text and never cuts an arm.** `optimizer_manifest.py::initial_sources` still lists `capo:capo_init` although that gate walks no seed. The GEPA half was closed at
   `reads_parent`; the same question for `initial`: does any node buy those rows under this gate? A text without `initial` stays accepted.
3. **A cut's ledger line now names every arm's cells**: at CAPO's shipped sizes, a record built by hand with all 14 arms at the look is 9 KB at the first look and 73 KB at the ninth, against 0.75 KB before. If the arms share one order,
   say the cells once (a shared prefix and each arm's count), and show a replay still decides alike. If that costs more than it saves, one sentence why.
4. **A root whose prompt text holds `,word=` is refused** (`path_patch.py`): `a:origin_prompts.solver.fields.instruction=Call solve(x,tol=0.1) first.`, and `root_spec` still prints such a root as a command, which is then refused when typed.
   Root: one spelling both sides share, for instance a value in double quotes read whole as a JSON string, printed so where the text needs it. No text typed without quotes may change its meaning silently.
5. **An attempt at a command that does not exist stands on no trail any more.** `presentation/api/deps.py::asks_read` judges by the matched route's name, never by the method, so a POST to an unknown act (404) or to a read's path (405) counts as a
   read. By method and route.
6. **When the trace viewer fails, its reason stands nowhere**: the fix that keeps its address out of the ledger left neither the server log nor `send-traces` a word beyond the exception's name. The operator's own log and terminal say
   the reason with the address's user part taken out; the ledger and every served answer stay as they are.
7. **The host's first web sign-in while a file under the terminal's folder is open** (Windows) still strands the terminal's campaigns: `identity/accounts.py::claim_default` writes the host's id into `default/user.json` before it tries the
   move, so the guard in `browser_sign_in.py` takes the host's account as already open. Root: the move first, or both or neither; a second sign-in after the file is let go ends with one folder.
8. **What replaced `fields_match` tells less, and no page says so.** v0.9.2 named the failed fields on each missed row and gave each field's share an arm. Now both need a second evaluator part beside `fitness`,
   `fields: (same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))`. The onboarding step, the dataset guide and the changelog's upgrade section give that part with the fitness text; the changelog bullet's formula is
   quoted as its neighbours are, so that it loads when pasted. `docs/research/structured-output.md:96-107` still names `Scorer.grade`, `HIT_THRESHOLD` and a map-valued part the page never defines.
9. **Breaking changes the changelog still leaves out**, each to be checked against v0.9.2's tree: answer fields `fitness_terms` to `criterion_reads` (dashboard, round, hierarchy), `cell_terms` to `cell_bindings` (pipeline, draft answers), `fitness_unit` to `unit` (a
   dataset's cells), `refused_arms` to `refused_roots` (evidence); `machine-status` dropped `capacity`, `bound`, `unloadable`, `unswept` and gained `faults`; the event kind `scoring_locked` is gone, `evaluator_bound` is new; the code
   `search_split_holds_no_round` is gone; a backend key named like a shipped evaluator part (`mean_latency`, `mean_cost`, `mean_tokens`, `error_rate`, `degraded_rate`, `mean_retrieval_shortfall`, `recall_at`, `node_recall`,
   `cache_hit_rate`) is refused. The line "a fork serves `layer` … where it served `issued_by`" names two fields neither release publishes: out.

- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 17b139f02` once. A decision moves only by point 1 or 2, on a text no shipped setting uses: say so with the legs. **Push** `wip/je1` after every commit, `arc/je1`,
  `out/je1-report` (under 45 lines: a line a finding with red and green; rows to file). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
