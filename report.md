# wm1 · one wire model per subject (R24)

Base `81e7d346c` (`arc/ln17`; not an ancestor of `release/next` `afd737e`). origin/main dated 2026-12-18.
Tip `arc/wm1` = `0bcecc38d`. Six of R24's 31 rows closed; 25 stand.

| link | commit | promptpotter/ | tests/ | test_lines / test_facts |
|---|---|---|---|---|
| 1 strike the closed row | ed01541ff | 0 | 0 | 16912 / 231, unmoved |
| 2 pairs for every row, terms worded | 29c33f584 | +12 −30 | 0 | unmoved |
| 3 a subject is its address and its mask | 0bcecc38d | +57 −120 | +1 −1 | unmoved |

LEAN: package_lines 110908 → 110827; webapp +50 −106. No fact added or deleted.

**Link 3.** Evidence, `verify`, `pipeline?at=` and the command log take the hierarchy address, a mask after it.
The `kind:` grammar, `;in=`, `SUBJECT_ARITY` and served `facts.subject` go.

**Gate** `--py --web --against 81e7d346c` at the tip: 31 of 32 green. `equals-main` is red, as link 2 intends: a full
diff of all 115 legs moves `dashboard.json` `reading.criterion_reads` alone (a dict, now its worded text). Decisions and
requests are UNMOVED in the 108 legs that file a trace; the other 7 file none. L4 identity digests are the same.

**Keys.** The landing key moves (`command log` alone). SERVED_CONTRACT moves. No behaviour key moves.

**Wipes.** A command log spelling `campaign:…` or `cycle:…` refuses the landing until `land-data --reset`, which drops
the run data. **This includes the box's log: decide the reset before deploying.**

**Decided in-run.** The log's subject grammar became its schema's pattern in place of a validator: as a validator the
key stood still, so a root at the base key would have skipped the landing and failed at its first read.
`wip/wm1` holds this as a separate commit; its tree equals `arc/wm1`.

**Holdout hunks (re-points).** `scripts/offline_run.py` `at`; also `tests/edges/test_send_hold.py` `subject`.
**Other chains' files touched:** none.
**Not run:** the page was not looked at by eye, and no old root was landed (the refusal was probed on the type).

## Rows closed (re-test before → after)
- wait row: already closed at base; a wait on a deleted workspace's log remakes nothing (probe).
- round file's terms: `fmtSigned` worded them → gone, `criterion_reads` served as text.
- dashboard stamp: a `model_dump(mode="json")` hashed computed words → 0, it hashes the filed dump.
- `Stores.stamps`: no caller → gone.
- a pair's config diff: unread under a metric that cannot score a side → a pair for every row.
- evidence subject: two spellings on the wire → one; the old ones refuse (probe).

## Rows that need a person's eye
- Hand words with no served table (`OpenedCell`, `SpendBuckets`); the steer fork's ticks; the terminal's hand words
  (some pinned by `tests/journeys/test_spend.py`); EP 08 wording; the check-in's silence on the terminal.

## Rows left, no cut found
- Outer arm's id in an inner row (needs the outer's labels in the inner fold), `user_added`, the model row's
  `permitted`, the draft widen (`launching.py` is rs1's), a cap-ended arm, two deaths, `DraftCampaignWire`.
- Not probed: GEPA's composite, and the TermNorm, MCP and intake rows (outside this repo or on the box).

## Rows to file
- A stored field whose grammar only a validator holds moves no landing key when it changes (R24 or the landing's root):
  the command log had it; the other `AfterValidator` fields of filed records were not audited.
- `docs/specs/roadmap.md:372` still says `evidence --subject campaign:<id>`; now the bare id (not mine to edit).

## Symptoms
- `equals-main` prints one entry per moved file, so attributing a move took a separate script.
