# nx-faces: report

Base `f8988914` (`base/roots84`), `origin/main` last moved Mon Dec 28 15:51:58 2026 +0100. Arc `arc/nx-faces`, two commits, both roots built.

**1. The read faces stay; the bench stops restating them** (`c0c25e1`). The contract itself reads `Lineage` and `Replay` (rank A0) while what fills them needs the session (A3 up), so a member importing the implementer runs against the ladder. It would also put the whole bench in a plugin's `import_closure`, so every bench edit would re-key it. The faces are what `node-standard.md` promises.
`Lineage`, `Parent`, `Ruler`, `Bounds`, `Target`, `Progress`, `RoundPanel` are frozen records the bench fills; `Parts`, `Calls`, `Children`, `Replay` stay protocols. A step is handed values and calls, never an object holding the cycle, so a question, a rival's answer or the book is not within reach.

**2. A setting** (`e5b25c5`)

| Type | Before | After |
|---|---|---|
| `ParamFacts` | a key's facts | the one row a node holds; also reads a value (`read`) |
| `NodeParam` | a copy of it with `key`, `kind`, `knob` | gone: `PipelineNode.facts`, `kind_of`, `opens` |
| `knob_schema` | a member's knobs as a raw schema, re-read per row | `PipelineNode.knobs`, already in the served row's words |
| `Setting`, `NodeConfigParam` | the served row | the same |
| `AxisValue` | a word and two flags | gone: `axis`, `inert`, `user_added` are lists of words |
| lever functions | five, and the value folded twice | three: `_levers`, `_lever_fields`, `_on_menu` |
| `param_options` | itself and two helpers | one read |
| `KeyLock`, `ManifestNodeOverlay`, `KnobText` | an ask, a file's shape, a formula's text | the same: none is a setting |

**Size** (`complexity_ledger.py`, base → tip): package_lines 104023 → 103773 (**−250**: −175, then −75), package_functions 6524 → 6432, package_types 1761 → 1750, browser_lines 30219 → 30217, tests_lines 9771 and tests_functions 487 unmoved. No count rose.
By file, both roots, +/−: `node_context.py` 182/351, `optimizer_contract.py` 185/190, `pipeline_schema.py` 63/111, `optimizer_manifest.py` 40/62, `pipeline_parsing.py` 4/11.

**What a plugin's author must change.** `Dropped` is `Lineage.dropped()`; `measured`, `lift_levels`, `line_reads`, `nodes_ran`, `budget_rounds` are called; `RoundPanel.block` is a value; `CycleRead.refusal` is gone. The example plugin loads unchanged.
**What a user notices.** Nothing on the page. The refusal of a menu laid on a `model` lever now shares its text with the refusal of an unknown lever.

**Proof.** Full `gate.py` at the tip: 28 checks green (22 unchanged since green).
- `equals-main` **did not run**: this tree's `gate.py` has no such check. In its place, all 529 requests of the offline legs are byte-equal to base, and 29 of 30 traces; the last, `potter/capped`, varies on the unmodified base too (Symptoms).
- Setup rows, options and indistinct rungs of all five optimizers, over 36 made-up model capabilities and two ladders: equal, once `AxisValue` is read as lists. Levers: byte-equal. The page was typechecked and built, not looked at in a browser.
- Digests: `gepa` 66c4f74ff0c8f453 → 5a042a08350ba8c9 (root 1), `potter` bc206585641355b0 → 6476324ddb71cfbe → f422a38473cefec8 (both roots); the hashed syntax of lines the straight run never runs. `estimator`, `capo`, `capo-pobb`, `levi` unmoved.

**Wipes.** The landing key moves, 9c9340b885b0fd2a → 4777fc0d6a5b769a: a filed `resolve-origin` answer holds the served row, so runs of an earlier release are set aside at landing.
**Decided in-run.** `param_options` and `_infer_param_types` were folded too: they answer "what values it may take" and "of what type". `pipeline_parsing.py` is outside Owns. One draft reordered a lever's schema keys and moved three L4 legs' requests; the legs caught it and it was fixed before the commit.
**Owed.** Nothing.

## Rows closed
None: the ledger names none of these types.

## Rows to file
None.

## Symptoms
- `potter/capped` (offline leg): its trace takes one of three shapes from run to run (md5 efd67ac1, 17353abc, 52f0d1a6), on the unmodified base as on the tip. Sampled about 8 runs of base and 7 of root 1. Suspected root: the leg stops on a cap read against wall-clock timing, so one more step does or does not fit.
