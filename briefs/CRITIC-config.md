# Critic: a setting is changed one way (DESIGN-config.md)

Read at `pp-root` c1b3cc6ec1. Reading and counting only: no gate, test, offline run or paid call. "Counted" is an `ast` span script or
`git grep`; "≈" is my estimate. L-numbers are lines of the design.

## 1. Verdicts

| Slice | Verdict | Why |
|---|---|---|
| 1 the lock | **build, changed** | Right form. Two of its three rules cannot live in `narrow`: the lock would open and nothing would move. |
| 2 the dataset's one home | **build, split** | 2a, the key list, works alone today. 2b, dataset and served values apart, is a riskier second step. |
| 3 one patch | **build, changed, after 1** | Good cut, but the forks' own fold must stay: without it a free account's fork loses its own pick. |
| 4 the finished call | **build, less the judge's floor** | Requests stay equal, by reading. Two effects are unsaid. I did not recount its −70. |
| 5 one menu | **build** | Best gain for its risk: a new model becomes one row. It misses one menu. |
| 6 a tunable is one row | **drop** | Two of the maps it deletes have 38 reads. ≈30 lines are left; take them when the file is open. |

**Order: 1, 2a, 4, 5, 3, 2b.** 3 cannot go before 1: a fork from the page would still carry its padlock rows beside the patch, two forms for one
act. 4 and 5 stand without 3. Slices 1 to 4 share `pipeline_resolve.py`: a chain, not side by side.

## 2. Slice 1, the lock

**118 lines, 9 functions, 1 type: right** (recounted). But not all they do is replaced:

1. **"Closed by default" cannot sit in `narrow`**, which runs again on a schema already narrowed: potter's `bundle.py::l1_target_schema` holds prompt
   fields and says nothing of the model. The default would close it again there: the page shows it open, the search never moves it. *Fix:* one
   layer under the campaign's locks, in one place (what `searched` does now, ≈5 lines).
2. **`narrow` can only close today.** `open: true` over the default needs it to re-open a key that is held, and only such a key.
3. **"The value that runs is always allowed" is not readable in `narrow`**: it sees the backend's and the dataset's value, not the campaign's, the
   start's or the candidate's. *Fix:* hand it what runs; use it only where a list is stated, else an opened model's menu shrinks to one
   value and nothing moves. The check for the babysit right (`permitted_narrowing`) must not see it, or any typed model sanctions itself.
4. **"One allowed value is closed" exists**: `PipelineSchema.pinned`. A second spelling also changes shown padlocks. Drop the rule.
5. **`_narrowing_follows_schema` is not replaced.** When a draft's answer schema loses a field, it drops that field's lock; with "an unknown key is
   refused" such a draft could no longer start. It also keeps a new child of a locked object closed. Keep ≈8 lines.
6. **The refusal of an unknown or unoffered key belongs in `Resolution.refuse_unrunnable`.** In `narrow` it makes a draft unreadable, so unrepairable.
7. **Four places say "close everything" with an empty list** and must now name each key: `mint.py::_prompt_axes_only` (a comparison searches prompts
   alone), `inner/tasks.py::seat_layer` (L4's answering model), `bundle.py` (a node never seen running), `teleprompter.py` (all but `tune`).
   One missed key breaks the comparison's fence without a word. One helper, used by all four.

**What changes and the design does not say**
- **The switch is refused on every dataset we ship that lists its keys**: nine files, all without `model` (`git grep -n param_keys -- research/datasets
  promptpotter/assets/datasets`). `--set config.optimizer_narrowing.llm_only.model.open=true` works on uploads and on datasets with no list; elsewhere the
  padlock is dead, today too. That is a second lock, by omission. With the default closing both keys, the files can offer `model` and `reasoning_effort`:
  nothing more is searched, and one switch works everywhere. **Needs the operator's yes**: `email-tagging` keeps its model closed on purpose.
- A prompt field the campaign held can be opened again on a fork. Today it never can. Better, but visible.
- A fork that names a candidate pins the running model today (it files it as the only allowed one). The new form does not. A fix; name it.
- A steer outside the list sent in the same press is refused today (`LaidSpan.narrowing`). Rule 3 swallows that refusal.

**"A key that appears later is open": in four places, not one.** A live draft; a new campaign after its backend gained a key; a root started from another
campaign's locks; a new field of an answer schema. A fork is safe. The cost: the search may try a number nobody meant to free, such as a longer answer
limit, so candidates may cost more, inside the run's budget. Acceptable; say it.

**Size: net ≈ −110 to −135, not −160.** ≈25 of the 118 lines come back (points 1, 3, 5), and the additions are ≈55 to 60, not 30. That passes the design's
own stop line of 100, narrowly. **The named check proves nothing here:** no offline leg sends `node_narrowing` or opens a lock (`git grep` in `scripts/`).

## 3. Slice 3, one patch

**The table, its real rows from the code**

| Who | May set | Refused today by |
|---|---|---|
| definition file, `--config`, embedded run, teleprompter | everything, **budget too** | the type |
| a check-in's edit | everything, but of `optimization` only optimizer, nodes, arm gate, halt fitness | `ConfigEdit` |
| a named start, beside its file | those four, the split, the seed | three payload fields |
| a root | optimizer, nodes, arm gate; prompts beside | `RootPatch` and a validator |
| a fork | node values, locks, evaluator, optimizer nodes; prompts beside | `CycleStart` |
| a rebase in a run | optimizer nodes, evaluator, budget by its axes | `ConfigOverrides` |
| the score lens; an L4 arm | one evaluator part; optimizer nodes | `lens_overrides`; `OuterArm` |

- **It is the same rule written as data.** The seven types are 50 of the 198 lines (counted); the table and its refusal are ≈25. The gain is in the
  translators, 148 lines. The slice is worth it for them. A root still needs a small type: prompts beside a patch.
- **L64 contradicts the code's use:** "a named start: all but the budget" refuses every `--config` that states a budget, as the offline legs' do.

**The campaign typed 0.7, the dataset says 0.0, the adopted candidate cleared the key and sends none**

| Step | Today | New, as written |
|---|---|---|
| the candidate's document | lacks the key (`NodeCall` drops a null) | the same |
| a fork of it | nothing to lay, the campaign's shows: **0.7** | laid key by key over the campaign's: **0.7** |
| the same, its "emptied" mark kept (L54) | not possible | the campaign's goes, the dataset's shows: **0.0** |

The candidate sent **none**. No form gives that: a fork does not run its candidate today, and the slice does not mend it. File it as a row.

**A worse case, not named.** L77 folds the fork's candidate and patch into `pipeline_overlay` and drops `start_overlay`. In `PARAM_LAYERS` the campaign lies **under**
the free tier's values and the start **over** them, and those values are frozen at the mint (`MintLaid`). A free account on `qwen3.7-flash` was given
thinking `none` and forks with `low`. Today it runs `low`; new, `none`, and nobody is told. A fork onto `gpt-oss-20b` would run at `none`, which that model
refuses. L79 still lists a start layer, so steps 3 and 4 disagree. Swapping the layers is no way out: a campaign that names a model would then drop the
tier's level. *Fix:* `LaidSpan.over`, `runs` (15 lines) and `start_overlay` stay. R41's own text says "the starts keep a fold of their own".

**No fork leg covers either case.** `FORKED_ORIGINS` names a candidate and types no value; `FORKED_DRIFTED` and `COUPON_CLAMPED` steer a temperature, name no candidate, and
the tier bounds no temperature; `rebased/` lays optimizer nodes; the served presses are previews. The slice owes both forks as a check.

**Net ≈ −165, not −200.** `--config` over the dataset's block: the default legs copy the block and only add, so I expect equal decisions. Not checked: legs that send a part.

## 4. Slice 2: does `accepts` replace dc3e0d60a's list?

**For the default host, yes, and without the split.** Once `llm_only` states `accepts` without `route_order`, `pin_default_routes` can ask `reads`. That is, near certainly
(`JUDGEMENT-ln33.md`), the move of the 107 legs. **Only a host written in a dataset file needs the split**: a dataset's own keys count as read (`pipeline_parsing.py:419`).
- **It loses facts.** dc3e0d60a states keys per provider (seed and thinking level: not to Anthropic; the price cap: OpenRouter alone, so `price_capped_on` stays), per node
  (`entity_profiling` drops the seed, `llm_ranking` the seed and the level; our template covers `llm_only` alone), and for six connectors. Say so in the ledger.
- With `accepts`, every key not named is refused at Start. The list must hold `seed` (every L4 seat lays it), the text or JSON toggle, the answer fields and schema, `max_price`, `input_bytes`.
- **2b costs more than +8, ≈ +20 to +30.** `current_config` holds the dataset's values today and is read at 12 places outside the optimizer selection, the free tier's choice
  of model and the page's rows among them. It mends two wrong answers; give it its own check.

## 5. Which keys move

- **"Only slice 2 moves behaviour keys" is false.** An optimizer's key also hashes the code of its package that its straight run never reached, and the **names it imports**
  (`offline_run.py::unrun`). Slice 3 removes `ConfigOverrides` (`potter/escalation.py:18`); slice 6 removes `NodeParam` (`l1_wire_schema.py:24`); slice 1 moves potter's key if
  `bundle.py` imports another name. L137 would stop good work. *The stop is: decisions or requests differ.* Slice 3 also reshapes the `rebased/` trace.
- **Slice 4: optimizer requests stay equal**, by reading: default host, clamp, then the draw's seed, from the same sources. Two conditions: the finished call stays out of the
  schema an L4 outer run is shown, and the clamp's seed stays out of the finished call.
- **Unsaid in slice 4:** the default host enters the treatment. When a release moves a model's default host, each open campaign on it diverges at resume, and L4's cells are bought
  again. Today the host changes in silence. More honest, but the operator must know.

## 6. Section 6, item by item

- **Real:** 1 (small), 5, 7 (most for a free account), 8 (it also changes what is typed after `--root`: `config_overrides.…` today).
- **2, ask with the full sentence:** a complete file's missing keys then come from the dataset.
- **3, a side effect dressed up.** On a fork "empty" means "without the candidate's value, the layer below shows"; the field says so. Drop it.
- **4, half real.** The refusal, yes. But it also ends sharing one typed list among roots by who declares each node. **Would annoy.** Take the refusal alone.
- **6, not a refactor.** It changes paid calls, unmeasured, and the four graders state 1,024 in their own text. Out; its own question.
- **9, contradicts L118** ("Start writes the model"). If the file holds the picked model, nothing changes for the model, but a picked temperature is lost. **Would annoy.** Say which.
- **Missing:** the visible changes of my sections 2 and 5; a draft gains the optimizer settings it refuses today.

## 7. What the design missed, and the edits

**Can also go:** `permitted_narrowing`, which wraps the lists in the lock's type only for `permitted_models_from_narrowing` to take the model out again (one function, slice 1). The lock by
omission in nine dataset files. **A seventh menu:** `connectors/termnorm.py`'s `uploads.available_models`, the one an upload shows; slice 5 leaves it, so two lists would stay.

**Edits:** L71-72 the rules leave `narrow` (section 2) · L64 a declaration may state a budget · L61, L77-78 and item 3: the forks' fold and their "empty" stay · L108 take out `runs`, `over` · L110, L122, slice 6:
drop · L117 −110 to −135 · L118 2a and 2b, together +20 to +30 · L119 −165 · L124 **≈ −370 lines, ≈ −20 functions, ≈ −7 types**, not −500, −30, −9 · L137 the stop · L157 out · L169 waits for
`pp-old` alone · L176 a check that opens a lock · L187 add `termnorm.py` · L201 2a needs no split · L215-216 four places.

## 8. Checklist for the builder of slice 1

1. Start on the tree after `pp-old`. the operator's answer first: do our datasets offer model and thinking level?
2. The type: per node, per key, `open` and `allowed`, laid key by key; `Lay.UNION` goes. An empty `allowed` still means "nothing may be picked" (the free tier writes it).
3. The default lock is one layer under the campaign's locks. `narrow` opens a held key, never one the dataset does not offer.
4. The running value is handed in, used only where a list is stated, and unseen by the babysit check.
5. One helper closes a node's keys, in the four places of section 2, point 7.
6. The refusal in `refuse_unrunnable`; a draft stays readable; stale `description:` locks go with the schema edit.
7. The page sends only the pressed lock or changed ticks. `ParamIntent`, `narrowing_of` and `CutRead.rows` go in the same commit.
8. Rewrite too: three `promptpotter-self` files, `lockReason`, `optimizer_contract.py:1180`, `datasets.md:47`, `test_pipeline_overlay.py`, `test_host_coupon.py:395`, `conftest.py:165`.
9. Prove, unpaid: an opened model stands in L1's reply schema, and in a fork of that run; a comparison's root offers no setting; an L4 seat's answering node offers none; a draft whose
   schema lost a locked field starts; an unoffered key is refused by name.
10. Every leg's decisions and requests equal. Potter's behaviour key may move by an import: say so. Count with `git diff --numstat`: fewer than 100 below zero, stop and report.
