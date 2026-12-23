# r19f report: a behaviour key reads no prose, and of a module only what is read

**Base** `b2bb0de6d`. **Tip** `arc/r19f` = `fdc9a936e`, one commit (`wip/r19f` holds the same tree). `origin/main` last committed Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** proof green but for the one red the brief allows.

**Link** (`scripts/offline_run.py`, the walk under `unrun`)
- A class docstring is keyed only on a class under `OptimizerResponseModel`, told by its bases (`_PackageSource.on_wire`, `_NormalForm.class_body`). Bases that do not tell keep it, printed.
- A name read off a module object is the binding it names. A module that escapes is keyed whole, printed.
- `_unvouched`'s docstring says an un-run error's message is keyed.

**Size.** `scripts/offline_run.py` +58/-7; `promptpotter/` code, tests, webapp 0. `package_lines` 114854, `test_lines` 17530, `test_facts` 239, all unchanged; no `BASELINE` row moves. Not LEAN: the 51 net lines are the two rules, and nothing in the walk became dead. No fact, wipe, step or ledger hunk. Judge file edited under the brief's leave: those defs, plus one import, `UnrunCode.whole` and the print of it in `behaviour_keys`.

**Printed by the build:** no class whose bases do not tell. One escaping module, potter's: `dispatch.injections` (`registry.py` imports it as an object).

**Probes** (scratch copies, not committed): all as the brief asks, below.

**Pieces keyed at base and not at the tip:** all in `optimizer_contract.py`. No fence file of the built-in names any of them (an AST search over those files, 0 mentions), so none is a stop. List below.

**Gate** `--py --web --against b2bb0de6d`: 33 checks, 1 red, `journeys`: `test_a_waiting_send_names_holds_that_were_open` alone (56 passed). `equals-main` ok: 107 leg lines UNMOVED, none moved. The regenerated keys are a fixpoint.

**Digests.** Estimator equal. All five treatments moved, through their keys alone.

**Decided in-run**
- "Wire model" is `OptimizerResponseModel`, not any pydantic model: `RowKnobs` is pydantic too, and consumers of a knob schema read only its `properties`.
- `docs/architecture.md` §0.5 stated the old rule, so it is reworded (+5/-5), outside the brief's file set.

**Finding.** `OptimizerResponseModel` drops its class description from the schema it sends, so no wire docstring reaches a request today. Keying it, as decided, is the safe side only: rewording one of potter's six documented wire models still re-keys potter.

**Limit.** A name that another contract def reads, but no built-in does, is past the engine edge, as with `from module import X`: `NodeMember` is no longer keyed though `Proposer` reads it.

## Lines for the lander
- The R19 row ln1 found is closed; R19's sequence row names r19f.
- CHANGELOG: none. Line 26 already says every built-in's key changes once, and that a reworded docstring leaves it.

## Rows closed
The R19 finding of ln1 and lv1b (it had no ledger row at this base). **Rows to file:** none. **Symptoms:** none new.

## Keys
| built-in | key base | key tip | treatment base | treatment tip |
|---|---|---|---|---|
| capo | `65bc4542151190a3` | `613c818674c48c15` | `40667827dd4e54b8` | `0142eaa9f931eab4` |
| capo-pobb | `9c72b9b23eb2f868` | `9716b2591210675e` | `bddfbaa2cfead87d` | `9dd823084ed24b37` |
| gepa | `911f03092eff8950` | `81f83bc14133f9f0` | `74647c6bd69d8ea3` | `d569a1bba92fc608` |
| levi | `6388c16a3fd363c7` | `fcf21d5b17ec377b` | `ea590bc9aa263830` | `52b746ae22e461e3` |
| potter | `6e026937c0dbfe40` | `82365d35b70d853a` | `325ee5247153e9df` | `e5cd09e427f139ea` |

## Probes: which keys' un-run material moved
| edit | moved |
|---|---|
| `Omittable` docstring; a comment; `RowKnobs` docstring; `row_policy.py` module docstring | none |
| `optimizer_contract.py::_validate`, read by no built-in | none |
| `RoundPanel` (read by gepa alone) | gepa |
| `ReviewStat` (read by potter alone) | potter |
| wire docstring `L1Variant`; `ForkProposal` | potter |
| `n_variants_steer_cap` 3 → 4 | potter |
| un-run branch, `capo/members.py` | capo, capo-pobb |
| un-run line, toolkit `rewrite.py` | capo, capo-pobb, gepa, levi |
| un-run refusal text, `rewrite.py` | capo, capo-pobb, gepa, levi |
| registration order, `schemas.py` | potter |
| a constant 1 → 2 behind two imports, read as `optimizer_contract.X` | capo, capo-pobb |

## Pieces keyed at base, not at the tip
Docstrings also dropped, in pieces still keyed: every documented class but potter's `ForkProposal`, `StandingForkProposal`, `L1Recombination`, `L1Variant`, `L2ContextOutput`, `VariantEvidenceGrounding`.
```
capo base 239 tip 201 gone 38 new []
    promptpotter/application/optimizer_contract.py 38 <Expr@1069> <If@53> AccessKnob Adapter AxisMemory BEHAVIOUR_KEYS_FILE BehaviourKeys CheckResult Controller ENTRY_POINT_GROUP ESTIMATOR_CORPUS_MAX_BYTES KnobDraw LengthKnobs NODE_MEMBERS NodeMember OPERATOR_SEAT Omittable OperatorSeat OptimizerPhase Parent ReadArm ReviewReading ReviewStat RoundOpening RoundPanel RoundWalk Selection Selector ShotCap Steer Transcript WalkedMembers _MemberShape _corpus_held _member_kind _validate llm_nodes unfit_pipeline
capo-pobb base 232 tip 194 gone 38 new []
    promptpotter/application/optimizer_contract.py 38 <Expr@1069> <If@53> AccessKnob Adapter AxisMemory BEHAVIOUR_KEYS_FILE BehaviourKeys CheckResult Controller ENTRY_POINT_GROUP ESTIMATOR_CORPUS_MAX_BYTES KnobDraw LengthKnobs NODE_MEMBERS NodeMember OPERATOR_SEAT Omittable OperatorSeat OptimizerPhase Parent ReadArm ReviewReading ReviewStat RoundOpening RoundPanel RoundWalk Selection Selector ShotCap Steer Transcript WalkedMembers _MemberShape _corpus_held _member_kind _validate llm_nodes unfit_pipeline
gepa base 229 tip 188 gone 41 new []
    promptpotter/application/optimizer_contract.py 41 <Expr@1069> <If@53> AccessKnob Adapter AxisMemory BEHAVIOUR_KEYS_FILE BehaviourKeys CheckResult Controller CountKnob Draw ENTRY_POINT_GROUP ESTIMATOR_CORPUS_MAX_BYTES Initializer KnobDraw LengthKnobs MintFacts NODE_MEMBERS NodeMember OPERATOR_SEAT Omittable OperatorSeat OptimizerPhase ReadArm ReviewReading ReviewStat RoundOpening RoundWalk Selection Selector ShotCap ShotKnobs Steer Transcript WalkedMembers _MemberShape _corpus_held _member_kind _validate llm_nodes unfit_pipeline
levi base 161 tip 110 gone 51 new []
    promptpotter/application/optimizer_contract.py 51 <Expr@1069> <If@53> AccessKnob Adapter AxisMemory BEHAVIOUR_KEYS_FILE BehaviourKeys Bounds CheckResult Controller CountKnob Draw ENTRY_POINT_GROUP ESTIMATOR_CORPUS_MAX_BYTES Eliminator Initializer KnobDraw LengthKnobs MintFacts NODE_MEMBERS NodeMember OPERATOR_SEAT Omittable OperatorSeat OptimizerPhase Parent Parts Progress RaceSnapshot ReadArm ReviewReading ReviewStat RoundOpening RoundPanel RoundWalk Ruler Selection Selector ShotCap ShotKnobs Steer Survivor Transcript WalkedMembers _MemberShape _corpus_held _member_kind _validate eliminated_arms llm_nodes unfit_pipeline
potter base 658 tip 629 gone 29 new []
    promptpotter/application/optimizer_contract.py 29 <Expr@1069> <If@53> AxisMemory BEHAVIOUR_KEYS_FILE BehaviourKeys ENTRY_POINT_GROUP ESTIMATOR_CORPUS_MAX_BYTES ElectsOnKnobs KnobDraw NODE_MEMBERS NodeMember OPERATOR_SEAT OperatorSeat Ranking RankingSelector ReadArm RewriteKnobs RoundPanel RoundWalk ShotCap ShotKnobs Transcript WalkedMembers _MemberShape _corpus_held _member_kind _validate llm_nodes unfit_pipeline
```
