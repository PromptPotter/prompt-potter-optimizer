# r16j: a hold is its own: its id spells no place, its book finds it by its fields, and a delete releases the ceiling it leaves

**Root:** R16 · One book; a hold is what the node's declared caps can spend; a door reads money once. This chain's part: a hold is its own (its id is minted once and names nothing; the book finds a claim by its job and subject and a ceiling by its campaign's directory, as fields; a delete releases the ceiling it leaves).
**File set:** `domain/records/money.py`, `domain/money_fold.py`, `domain/money_admit.py`, `infrastructure/store/campaign_store.py`, `infrastructure/store/wallet_store.py`, `application/jobs/launcher/admission.py`, `application/maintenance/steps.py` (one docstring sentence), `docs/operations/persistence-and-state.md` (one sentence), `docs/specs/data-root.generated.json` (two descriptions, regenerated); setup rewires in `tests/rules/test_money_admit.py`, `tests/edges/test_campaign_ceiling.py`; every other holder (by grep) read, never edited (§ File set). Disjoint from r21c's file set but `steps.py` (r21c: tail steps; r16j: `_wipe_campaigns`' docstring).
**Rows it dissolves:** R16 "A hold's id spells its ledger's place" (link 1); R16 "A campaign's delete leaves its hold on the book, at both doors" (link 2, its close narrowed: the step door is history, a reset reads no ledger, and ceilings filed before the landing stay open and inert, § Decided).

## House rules
**Model: Opus. BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a fresh fetch at your claim.
Record it and use it everywhere. **No designed red:** every check is green at BASE. Every def below was read at
release/next **`906c28cbb`** (v0.9.2: r13g, r10f, r30j, ded477040 in; r16h, r16i, r16f, r21c not): the def is the
cite, a line a hint; recount each at BASE.

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **No new test, no judge hunk.** The proof is the census, each link's probes (throwaways printed, never committed),
   `gate.py --changed` and the tip's `--against`.
2. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): each row closed, each line reworded and each CHANGELOG line rides your report, verbatim.
3. `python scripts/gate.py --against <BASE>` takes the revision. No xdist, no WSL gate. The
   co-author line names the model you run as.
4. Save every ~20 minutes: a `wip:` commit pushed to `wip/r16j`; commit as soon as a link's first edit compiles.
5. `scripts/complexity_ledger.py::BASELINE` and every generated file you regenerate by its script on your branch; the
   lander regenerates each after the cherry-pick. A BASELINE raise names its reason in that link's body.

**NOT LANDED (on `origin/release/next`; otherwise stop, saying which link's mark stands):** `git grep -c "def claim_id"
origin/release/next -- promptpotter/domain/records/money.py` prints a count (link 1; `906c28cbb`: 1), and `git grep -c
"\.release(" origin/release/next -- promptpotter/infrastructure/store/campaign_store.py` prints nothing (link 2;
`906c28cbb`: nothing).

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16j <BASE>`. If `origin/wip/r16j` exists, continue from it
(common.md § successor). Push only `wip/r16j`, `arc/r16j`, `out/r16j-report`.

**WAITS-ON (content checks at `<BASE>`; the bracket is what each prints at `906c28cbb`; a false one stops you, NOT
RUN, named):**
- **r13g stands landed** (it deleted `CampaignStore._release_pointer` and its call inside `delete_campaign`, which
  link 2 edits): `git grep -c "class _Stated" <BASE> -- promptpotter/domain/narration.py` prints a count [1], and
  `git grep -c "_release_pointer" <BASE> -- promptpotter/infrastructure/store/campaign_store.py` prints nothing
  [nothing].
- **Never beside r16f or r16i:** `git ls-remote origin refs/heads/wip/r16f refs/heads/wip/r16i` prints nothing
  [nothing].
- **The operator has not vetoed the delete decision** (§ Decided: a delete releases the ceiling it leaves; the lead
  names a veto in your dispatch): vetoed, link 2 is NOT RUN and its row stays.
- **BASE is green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:** `landing_key.json`'s `key` [`32e6e59479390a39`], the to-key of
  `steps.py::STEPS`' last `Step` [`32e6e59479390a39`; unequal to the key: stop] and
  `served_contract.py::SERVED_CONTRACT` [`8a857057c18b0b79`].

**Every link ends the same way:** its probes printed before → after, `python scripts/gate.py --changed` green, one
commit whose subject names `r16j link N` and whose body keeps common.md's form (probes; the lines the report carries
for the lander; smells fixed) and names `<BASE>`, then `git push origin HEAD:refs/heads/wip/r16j`. **No paid call.**

## ROOT, and what is decided
**R16 · One book; a hold is what the node's declared caps can spend; a door reads money once**
(`docs/specs/code-debt-cleanup.md` § R16). This chain's part: **a hold is its own.** Its id is minted once and names
nothing; the book finds a claim by its job and ledger and a ceiling by its campaign's directory, as fields; a delete
releases the ceiling it leaves.

**Decided (planner 2026-12-17, re-checked at `906c28cbb` 2026-12-18; build it, never reopen it):**
- **One door files a claim, a group's hold or a ceiling as a refiling of what the book already filed:
  `Money.refiling(hold) -> Hold`** (`money_fold.py`; named apart from `Hold.restated(bound)`, which moves a filed
  hold's bound under its own id, and from `as_filed`, which the judge and `steps.py` already use). `Money` gains one
  index, `by_subject: dict[tuple[HeldOn, str,
  str | None], str]`: each hold `on` cycle, group or campaign, keyed by its subject `(on, ledger, job)` (a ceiling's
  `job` is `None`), to its id. `MoneyFold._hold` feeds it (it files every hold; `MoneyFold._file` files bills, not
  holds), and an entry leaves in `MoneyFold._leave` with the hold it names (popped only while it still names that
  hold's id), so its lifetime is its hold's in
  `Money.holds`: a closed claim stays (its close never leaves it, and `campaign_store.py::claim`'s readers read it
  closed), a released ceiling goes. `value()` copies it per view as it copies `holds`. One read, `Money.of_subject(on,
  ledger, job=None) -> Hold | None` (off `holds`), and the door: `refiling(hold)` is *hold* under the id
  `of_subject` finds for its subject, else *hold* as minted. Every site that files a claim, a group hold or a ceiling
  builds its line through it, off the money it already read, under the admission gate every one of them holds:
  `money_admit.py::admit` (the claim, `:624`), `money_admit.py::reshare` (the ceiling, `:517`),
  `admission.py::land_admitted` (the claim, `:311`), `wallet_store.py::ChargeBook.file_claim` (`:210`, off
  `money_on(self.path)`), `campaign_store.py::hold_group` (`:358`). **The hold `refiling` returns is the one filed and
  the one carried on:** in `admit` it is the `claim :=` appended and passed as `pending` (`:624-625`), in
  `land_admitted` the `claim` filed and passed as `pending` (`:311-312`), so `reshare`'s `claim.restated(share)`
  (`:532`) restates it under the filed id; a raw `Hold.claim` left in `pending` would file a second id for one
  subject. A claim restated off its filed line keeps calling `Hold.restated` (`reshare`'s claims, `change_budget`'s
  job hold): untouched.
- **No read is stale for the subject it files** (at base a spelled id made a stale restatement land on the same hold;
  a minted one would fork it): every filer reads the book after the last filing on its subject, under the admission
  gate. `admit_job` (`:286`), `land_admitted` (`:308`) and `change_budget` (`:551`) each call `_account_read`
  themselves, so `request_jobs`' loop over a head-to-head's arms reads afresh per arm, after `_slots`' `file_claim`
  (`:249`) for the same job and cycle; a fork's `launching.py:551-553` admits, then lands, each reading afresh;
  `file_claim` and `hold_group` read the book themselves. Within one `admit` the lines filed together name distinct
  subjects (the job's hold, its claim, its campaign's ceiling). Census 1 places every filing site against this; one
  that files off a read taken before another filing on its subject stops link 1, named.
- **The mint:** `Hold.claim`, `Hold.group` and `Hold.ceiling` keep their signatures and mint `uuid.uuid4().hex`, in one
  private def of `records/money.py` beside them (a record module already stamps its own clock: `Hold.timestamp`'s
  `utcnow_iso`). `claim_id` goes, and with it every read of a hold by a spelled id: `money_admit.py::_claimed` (`:440`),
  `reshare`'s `holds.get(campaign.ceiling)` (`:512`), `campaign_store.py::claim` (`:633`), `::read_ceiling` (`:639`),
  `hold_group`'s busy check (`:352`: the holder's group hold through `of_subject`, open in `money.open`).
- **A ceiling's place is a directory, so it is named one:** `money_admit.py::CampaignShare.ceiling` (today "the hold
  it stands as (its directory)") becomes `CampaignShare.directory`; its readers `CampaignShare.spent`, `reshare`,
  `admit`'s `wallet_on(campaign=…)` (`:598`); `admission.py::_ceiling` becomes `_campaign_directory` (its two callers,
  `campaign_share` `:502` and `change_budget` `:557`), its docstring naming the directory, not a hold. `Landed`'s
  docstring stops naming `claim_id`. `docs/operations/persistence-and-state.md:101` places the ceiling as "the last
  `hold` drawing on nothing on the ROOT's ledger": it lives on the account's book, found by its campaign's directory
  (`CampaignStore.read_ceiling`); that sentence is corrected at link 1.
- **No step, no key move.** `Hold` keeps its fields and an id stays a string: the landing key hashes `ChargeLine`'s
  shape less its descriptions (`scripts/build_specs.py`), so L stays `32e6e59479390a39`. A fold checkpoint is keyed by
  the package's source (`read_model.py::_CODE`), so a book folded at BASE is refolded, never read with no index.
- **Ids already filed stay as filed** (`job@ledger`; a campaign's directory): opaque strings the index finds by their
  fields. The landed steps that spelled them (`steps.py`'s frozen `_Book.claim`, `hold_id=f"{job}@{held_on}"`, and the
  ceiling's) are history: untouched.
- **A delete releases the ceiling it leaves** (`ChargeBook.release`, one line), in the act, after its tombstone (the
  tombstone IS the delete, `_bank`) and before its tree goes, so a torn delete's retry (a designed path:
  `delete_campaign`'s own comment, "a retry of a delete torn anywhere finds them all", re-entered while the tree
  stands) finds the ceiling still filed. It is a second append, on the account's book, never the tombstone's write
  (the tombstone goes to the workspace's ledger, `account_trail.py::bank_before_removal`). Tombstone first: a release
  before it, torn, would leave a live campaign with no ceiling.
  - **The release def:** one private method of `CampaignStore` beside `_bank`, `_release_ceiling(store, campaign_id)`:
    it releases `store.read_ceiling(campaign_id)` where one is filed (`ChargeBook.release(ceiling.hold_id)`).
    `read_ceiling` reads by the campaign's directory off the owner's book, which an inner store shares
    (`stores.py::build_stores` builds every store on its owner's `ChargeBook`, `:129`), and a ceiling in `holds` is always open (a
    released one leaves). Inner campaign ids repeat across trees, so the store is passed, never `self` alone.
  - `CampaignStore.delete_campaign` calls it with `self` after `_bank`, a keepsake's too (`keep_results`: its tree
    stays, its ceiling does not). Its callers read it unchanged: `commands/campaign_acts.py` (inside `destroying`,
    then `strip_to_keepsake`) and `maintenance/landing.py`'s torn mint (`:574`).
  - `CampaignStore.delete_inner_tree` calls it with `inner` for each inner campaign as it banks it, before
    `rmtree_robust`, so its callers, `delete_campaign` and `jobs/reaper.py::reclaim_orphan_inner_trees`, release by
    it unchanged. The reaper's call holds no gate (`reaper.py:39`), and needs none: it deletes only a tree whose
    owner cycle is gone (`holder.load(owner[-1]) is None`, `:36`), and `stores.py::inner_tree` refuses a missing
    owner cycle (`:171-172`), so no other process files on those inner campaigns.
- **A deleted campaign takes no ceiling again:** `admission.py::_campaign_directory`, under the gate every caller
  holds, refuses (`NotFoundError`, as an absent directory does today) a campaign whose manifest reads it deleted
  (`campaigns.load_campaign(id)` with `lifecycle_status == "deleted"`: the tombstone IS the delete), beside the
  absent directory it refuses today; a mint before its manifest (`load_campaign` reads `None`) still passes, as its
  docstring says. Without it, a set-limits the dispatcher resolved before a keepsake's delete (`dispatcher.py:468-470`
  checks the ledger, outside the gate; `change_budget` takes the gate at `:547`) reaches `reshare` after the release,
  `of_subject` finds none, and a fresh ceiling is minted for a deleted campaign; so does one landing between a torn
  delete's release and its `rmtree` or `strip_to_keepsake`. No launch path changes: `_slots` already refuses a deleted
  campaign (`refuse_campaign`, `admission.py:226-227`). A stripped keepsake already 404s at the dispatcher (its
  ledger is no keepsake file, `layout.py:199`). Link 2 edits it.
- **The records say so:** `records/money.py::Hold`'s docstring (`:84`, "a campaign's ceiling, which stands") and
  `Release`'s (`:212-213`, what a release closes: add a head-to-head's group hold and a deleted campaign's ceiling)
  are reworded at link 2; both are descriptions in `docs/specs/data-root.generated.json` (`:2616`, `:2762`), which
  `scripts/build_specs.py` regenerates. The key strips descriptions (`build_specs.py::_wordless`), so L stays.
- **What is no delete, and keeps its ceilings open (inert):** a reset (`maintenance/reset.py::resetting`, the
  `reset` verb and `land-data --reset`) reads no ledger by design ("a reset follows a reshape this build cannot
  read"), so it gains no book read; the landed steps that wipe campaigns (`_wipe_campaigns`, `_wipe_cycles`,
  `_dropped`, `_inner_trees_wiped`) translate to the key they leave, whose delete left ceilings open, and reach only a
  home behind it (the desk and the box stand at `32e6e59479390a39`; no committed step home holds a ceiling); and every
  ceiling filed before this lands (the desk's book holds 4, each campaign gone). No step can release them: a step
  rides a key move, and none moves. Each is inert: no read but `of_subject` names a ceiling (`Money.leased` and
  `held_back` read account roots, `SpendBook._holds_out` a job's children, `_live` a job's hold, `account_spend.py`'s
  `_Bills` and the split-settle check bills alone; `Money.ledgers`, the one read over every hold, only stops a re-mint
  of a charged id), and `of_subject("campaign", …)` is asked only for a campaign that stands undeleted
  (`_campaign_directory` refuses an absent directory and a deleted manifest; `claim_campaign_id` never mints a charged
  or deleted id again). No served or derived shape carries a hold id. Census 2 prints each of those reads; one that
  reads a dead ceiling stops link 2, named. `_wipe_campaigns`' docstring ("The campaign ceiling's `hold` lines stay on
  the book, as `delete_campaign` leaves them") turns false at link 2 and is reworded to the key it leaves: one
  sentence, no code.
- **Data:** no shape moves, so no step. The operator's rule stands ("its fine if any data is gone").

**ROWS IT CLOSES (the strike is the lander's, from your report):**
- **"A hold's id spells its ledger's place"** (link 1). Re-test: `git grep -c "claim_id" -- promptpotter`
  (`906c28cbb`: `money_admit.py` 3, `records/money.py` 3, `campaign_store.py` 3) prints nothing; probe 3 (a claim and
  a ceiling restated after their ledger's spelling moves keep their ids).
- **"A campaign's delete leaves its hold on the book, at both doors"** (link 2). Re-test: probe 2 of link 2 (after a
  delete, no open ceiling on the book names the campaign). The row's re-test ("the book holds no hold line naming the
  campaign") cannot hold on an append-only book: the line stays and is released. Its text "restated by every
  `reshare`" is wrong at `906c28cbb` (`reshare` restates its own campaign's ceiling alone). Its "at both doors": the
  step door is history (above). The lander re-words the row's close so (§ Stale ledger cells).

**Standing, not this chain's:** R16's other 18 rows are r16h's, r16i's and r16f's, or stand by design (§ Report).

## File set (every file the chain may edit; any other is a cut)
- **Link 1:** `promptpotter/domain/records/money.py` (`claim_id` deleted; `Hold.claim`, `Hold.group`, `Hold.ceiling`
  mint the id; the one private mint); `promptpotter/domain/money_fold.py` (`Money.by_subject`, `Money.of_subject`,
  `Money.refiling`; `MoneyFold.__init__`, `_hold`, `_leave`, `value`, and `Money`'s one constructor call there,
  `:514`); `promptpotter/domain/money_admit.py` (the
  import `:15`, `Landed`'s docstring, `CampaignShare` and its readers, `_claimed` `:440`, `reshare` `:512-517`,
  `admit` `:598`, `:624`); `promptpotter/infrastructure/store/campaign_store.py` (the import `:38`, `hold_group`,
  `claim`, `read_ceiling`); `promptpotter/infrastructure/store/wallet_store.py` (`ChargeBook.file_claim`);
  `promptpotter/application/jobs/launcher/admission.py` (`campaign_share`, `_ceiling` → `_campaign_directory`,
  `land_admitted` `:311`, `change_budget` `:557`); `docs/operations/persistence-and-state.md` (`:101`, one
  sentence). Each holder census 1 prints, and no other def.
- **Link 1, outside `promptpotter/` (read at `906c28cbb`; setup rewires, named in the body):**
  `tests/rules/test_money_admit.py` (imports `claim_id` `:15`; `CampaignShare("c", "bill", ())` `:88`, positional, so
  no hunk; builds `Hold.claim("live", ledger, …)` / `Hold.ceiling("c", …)` at `:105-110`, unchanged; three rows read
  a `Money` by a spelled id, `:141` (`"c"`, the ceiling, and `claim_id("live", ledger)`), `:147`, `:153`: each reads
  the hold's id through `m.of_subject(...)`), `tests/edges/test_campaign_ceiling.py` (`:81-82` files
  `Hold.claim(declared.job_id, on, Budget(usd=0.50))` as another process's reshare would: it files the filed claim
  `.restated(Budget(usd=0.50))`, read off that book's money through `of_subject`). No `scripts/` file holds a name
  link 1 deletes or re-signs; re-grep at BASE (census 1).
- **Link 2:** `campaign_store.py` (`delete_campaign`, `delete_inner_tree`, `_release_ceiling`); `admission.py`
  (`_campaign_directory`'s deleted-manifest refusal); `records/money.py` (`Hold`'s docstring `:84`, `Release`'s
  `:212-213`); `docs/specs/data-root.generated.json` (those two descriptions, `:2616`, `:2762`, regenerated by
  `scripts/build_specs.py`, never hand-edited); `steps.py` (`_wipe_campaigns`' docstring sentence, alone).
- **Read, never edited (every other holder, by grep at `906c28cbb`):** `file_claim`'s callers
  (`admission.py::_slots` `:249`, `jobs/launcher/opening.py::land_job` `:110`, `bench/fork.py::land_job` `:197`,
  `tests/edges/conftest.py:126`, `tests/edges/factories.py:170`, `tests/edges/test_open_cycle.py:38`); `hold_group`'s
  caller `initialization/mint.py::_record_held` (its `release(hold_id)` reads the returned id); the closed-claim
  readers of `CampaignStore.claim` (`bench/fork.py:188`, `served_dashboard.py:401`, `session.py:248`,
  `infrastructure/llm/spend_book.py:254`, `tests/edges/spend_world.py:114`); `read_ceiling`'s
  (`served_dashboard.py:439`; `read_campaign_ceiling`, read by `armed_budget`, `run_limits` and
  `commands/launching.py:218`); `tests/edges/test_admission_holds.py:49` (a job's own hold
  by its id); `delete_campaign`'s and `delete_inner_tree`'s callers (`commands/campaign_acts.py`,
  `maintenance/landing.py`, `jobs/reaper.py`); `maintenance/reset.py`, `data_root.py::strip_to_keepsake`,
  `account.py::delete_account`; `spend_book.py`, `holders.py`; the judge (`tests/journeys/`, `scripts/offline_run.py`,
  `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`), which reads holds
  by `ledger` or by a call's own id (`served_leg.py:194`, `:816`, `:1491`, `:1721`; `offline_run.py:2390`).
- **Docs:** none cites a name the chain deletes or renames (census 1 over `docs/` and every `CLAUDE.md` at
  `906c28cbb`: `persistence-and-state.md:15` names `CampaignStore.hold_group`, which keeps its name); one places the
  ceiling wrongly (`persistence-and-state.md:101`, link 1).
- **Beside:** r10f, r30j and r13g are landed (moot). **Beside r16h** (`briefs/r16h-a-cells-parts-are-read-once.md`)
  and **beside r21c**
  (`briefs/r21c-a-seat-judges-its-arm-once-as-its-author-and-a-call-key-meets-its-models-range.md`): each shares only
  `steps.py`, with tail steps of its own; you edit one docstring sentence of `_wipe_campaigns`. Before each link print
  `git diff --stat <its base> origin/wip/<id> -- <your file set>` for each: a hunk in a file of yours but `steps.py`,
  or in `_wipe_campaigns`, stops that link, named. **Beside the evaluator chain's links 0 and A** (the one evaluator
  object; its id as your dispatch names it): link 0 commits nothing; link A may share `campaign_store.py`, a tail
  step in `steps.py` and `docs/specs/data-root.generated.json` with you. Run the same `--stat` check against its wip
  branch: a hunk of its in a def you edit stops that link, named; a generated file both touch is regenerated by its
  script on your rebased branch, never merged by hand. Its link B and later wait for you (its plan lands r16j before
  B's step). **Never beside r16f** (it edits `money_fold.py`, `money_admit.py`) **nor r16i** (it edits
  `records/money.py`).

**THE BAR:** readability first; names distinct and self-describing; every decision is made above. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Symptoms at BASE (each fixed in the link named)
1. `records/money.py::claim_id` spells a claim's id from its job and ledger, and three reads recompute it to find the
   claim (`money_admit.py::_claimed`, `campaign_store.py::hold_group`, `campaign_store.py::claim`) (link 1).
2. A ceiling's id is its campaign's directory (`Hold.ceiling`), read back by that spelling
   (`money_admit.py::reshare`, `campaign_store.py::read_ceiling`), and `CampaignShare.ceiling` and
   `admission.py::_ceiling` name that directory a hold (link 1).
3. `delete_campaign` and `delete_inner_tree` bank and remove a campaign and leave its ceiling open on the book (link 2).

## The keys
- **L, P, T, B unmoved** at both links: `Hold` keeps its fields and an id is a string, and the landing key strips
  descriptions (`build_specs.py::_wordless`). Check at each link with `python scripts/build_specs.py` and
  `python scripts/build_ts_types.py` and `--digests` line-equal. At link 1 both rewrite nothing; at link 2
  `build_specs.py` rewrites only the two descriptions in `data-root.generated.json` (`Hold`'s, `Release`'s) and
  `build_ts_types.py` nothing. Any other rewrite, or any key moving, stops that link, named.
- **The legs under `--against <BASE>`:** decisions, requests and derived files UNMOVED on every leg. Raw: each
  account book's claim, group and ceiling ids are fresh at link 1 (raw by nature, as a call's hold id already is,
  `spend_book.py`'s `uuid4`); a leg that deletes a campaign files one `release` line more at link 2 (census 3 names
  it). A derived or served file newly holding a varying id stops the link that moved it, named.

## What the planner trialled, and what it did not
Nothing was run. Read at `906c28cbb` and counted by `git grep`: every probe's before, the holders in § File set,
every remover of a campaign directory (`rmtree_robust(`, `strip_to_keepsake`, `reset.py`, the steps' removers,
`delete_account`), every reader of `Money.open` (`money_fold.py`, `money_admit.py::_live`, `admission.py:560`,
`spend_book.py:348`, `:367`, `:629`, `campaign_store.py:352`), and the four ceilings on the desk's book (all
`on: campaign`, id = ledger, none released, every directory gone). The committed step homes hold no ceiling (books
in `2a9d18bc048cc5b8`, `437e5045d3700d5a`, `88d7a519e9b05eae`: account, cycle and group holds alone). A critique at
`906c28cbb` answered the keepsake question: a stripped keepsake 404s at the dispatcher, and an unstripped one (a
set-limits resolved before the delete, or a torn delete) reached `reshare`, which `_campaign_directory`'s refusal
now closes (§ Decided). The box's books were never read (the lander reads them).

## Census (no commit; its output opens the report)
1. **Every read and mint of a hold by its id's spelling:** `git grep -n "claim_id\|Hold.claim(\|Hold.group(\|Hold.ceiling(\|holds.get(\|holds\[\|CampaignShare\|_ceiling(" -- promptpotter tests scripts docs '*.md'`,
   each placed: a claim's, group hold's or ceiling's spelled read (yours), a call's or job's hold read by its own id
   (not yours: untouched), a landed step's frozen spelling (untouched), a doc line (named; `906c28cbb`: none to edit).
2. **Who reads a claim or ceiling, and when:** print each reader of a closed claim (`CampaignStore.claim`'s callers,
   § File set) so the index keeps what they read; every restatement of a ceiling (`reshare`, from `admit` and
   `change_budget`) with whose ceiling it restates; each reader of `Money.open` and `Money.holds` that could name a
   ceiling whose campaign is gone (§ Decided says none but `of_subject`); what `read_ceiling`, `run_limits` and
   `served_dashboard.py:439` serve for a campaign whose ceiling was released; and every door reaching
   `_campaign_directory` (`campaign_share`, `change_budget`) with a deleted campaign, each refused there at link 2
   (a stripped keepsake 404s before, at the dispatcher). One that would re-file a released ceiling stops link 2,
   named.
3. **Over BASE's offline run:** per leg, the count of claims, group holds and ceilings on its account book, and of
   campaigns a leg deletes (the link 2 raw movers); and whether any derived or served file holds a hold id (`git grep`
   the leg homes' derived files for each id census 3 prints).
4. **Keys and counts at BASE:** L (`32e6e59479390a39`), the `STEPS` tail, P (`8a857057c18b0b79`), `--digests`;
   `package_lines`, `test_lines`, `test_facts` (`complexity_ledger.py::BASELINE` at `906c28cbb`: 111021, 18017, 246).

## Link 1: a hold's id spells no place
**Wrong (at base):** Symptoms 1, 2. **Owns:** link 1's files.
**Edits:** as § Decided states them: `Money.by_subject` fed in `MoneyFold._hold` and left in `MoneyFold._leave`,
copied per view in `value()`; `Money.of_subject` and `Money.refiling`; the uuid mint in `records/money.py` and
`claim_id` deleted; the five filing sites through `refiling`, `pending` carrying its result; the four spelled reads
through `of_subject`; `CampaignShare.directory` and `admission.py::_campaign_directory`;
`persistence-and-state.md:101`'s sentence. `Hold.restated` stands. Keep `MoneyFold._claims`
(each job's claim ids, closed with its hold) as it is: a different key, a different reader. No name the chain adds
holds the string `claim_id` (the re-test greps it).
**Probes (before → after):**
1. `git grep -c "claim_id" -- promptpotter`: `money_admit.py` 3, `records/money.py` 3, `campaign_store.py` 3 → nothing.
2. `git grep -c "holds.get(campaign.ceiling)\|holds.get(root)\|holds.get(claimed)" -- promptpotter`: `money_admit.py` 1,
   `campaign_store.py` 2 → nothing.
3. A throwaway through the production doors (printed, never committed): file a claim and a ceiling on a fresh
   account book through `file_claim` and `reshare`, rewrite the `ledger` field of both lines as a step moving the
   campaign would (a raw text replace of the ledger alone), then file each again through its door: each keeps its
   first id, and `of_subject` finds it at the moved ledger. At BASE the same rewrite leaves `claim_id`'s read missing
   the claim and `reshare` minting a second ceiling.
4. `git grep -c "uuid" -- promptpotter/domain`: `command_payloads.py` 1 (a comment) → `records/money.py` added.
5. A count, no world built by hand (printed): over every offline leg's account book (`projects/*/money_book.jsonl`
   under each leg home `scripts/leg_store.py::where` names, for BASE's run and the tip's `--against` run), the
   subjects `(on, ledger, job)` of `hold` lines `on` cycle, group or campaign that name more than one `hold_id`.
   Expected 0 at BASE and 0 at the tip. A subject the tip counts is named: a group hold filed again after its
   release (`mint.py::_record_held` releases its hold at the act's end) is a new act's hold, a fresh id by design,
   and is printed as such; any other (a claim or a ceiling with two ids) stops link 1, named.
**Stop-if:** a reader census 2 names reads a claim the index drops; a filing site census 1 adds holds no money read
under the admission gate; a derived file or a decision moves; any key moves.

## Link 2: a delete releases its ceiling in the same act
**Wrong (at base):** Symptom 3. **Owns:** link 2's files.
**Edits:** `CampaignStore._release_ceiling(store, campaign_id)` releases `store.read_ceiling(campaign_id)` where one
is filed, through `ChargeBook.release`. `delete_campaign` calls it with `self` after `_bank` and before its inner trees
and its tree go, a keepsake included; `delete_inner_tree` calls it with `inner` for each inner campaign as it banks
it, before `rmtree_robust`. The docstrings say so. `admission.py::_campaign_directory` also refuses a campaign whose
manifest reads `deleted` (§ Decided). `records/money.py`'s `Hold` and `Release` docstrings reworded, and
`data-root.generated.json` regenerated by `scripts/build_specs.py`. `_wipe_campaigns`' docstring sentence names the
key it leaves ("as `delete_campaign` left them at this key"), no code.
**Probes:**
1. r18e's zero probe over your `steps.py` lines: `git diff <BASE> HEAD -- promptpotter/application/maintenance/steps.py
   | grep -E "^\+(from |import )|^\+.*(model_validate|model_dump|Hold\(|Release\(|money_on|ChargeBook)"` prints nothing;
   `git diff -U0 <BASE> HEAD -- promptpotter/application/maintenance/steps.py | grep -c "^@@"` prints 1, that hunk
   inside `_wipe_campaigns`' docstring.
2. A throwaway (printed): a campaign minted with a USD budget (so a ceiling is filed), run zero rounds and deleted
   through the delete command's door, once plain and once with `keep_results`: `stores.charges.money().open` holds no
   `on: campaign` hold whose `ledger` is its directory after (BASE: its ceiling, open). The same over an inner tree
   through `delete_inner_tree` where census 3 finds a leg whose inner campaign files a ceiling; none → named, and the
   plain delete proves the shared def.
3. `git grep -c "\.release(" -- promptpotter/infrastructure/store/campaign_store.py`: nothing → 1.
4. A throwaway (printed): a keepsake deleted through `CampaignStore.delete_campaign(id, keep_results=True)` alone (a
   delete torn before `strip_to_keepsake`, so its cycle ledger stands), then a set-limits naming USD on its cycle
   through the command door: refused at `_campaign_directory` (`campaign not found`), and the book files no `hold`
   line (BASE: a fresh ceiling's line, under the directory's id).
**Proof:** `tests/edges/test_step_homes.py` green (no committed home holds a ceiling, so no byte moves); the tip's
`--against`.
**Stop-if:** a release moves a figure a live campaign serves; census 2 finds a read that names a dead ceiling or a
set-limits that re-files a released one; the release needs a book read past `of_subject`.

## Lander's checks (on the desk; never the runner's)
- `git diff <BASE> arc/r16j -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py` prints nothing.
- On the desk's data home, `land-data --dry-run` walks no new step (none is owed), and the desk's account book's
  claims and its four dead ceilings read back through `of_subject` (a read, printed).
- On the box (reading it is free): each account's `money_book.jsonl`, counted as the desk's was: its open `on:
  campaign` holds whose campaign directory is gone. The strike's text (§ Stale ledger cells, "every ceiling filed
  before this landing") carries both counts, the desk's 4 and the box's.

## Stale ledger cells (the lander fixes each at this landing, from the report)
- **R03, the sequence table** (`code-debt-cleanup.md`): its "Needs" cell still asks the operator "where a launch past
  its own limit waits", which `ded477040` decided and landed ("a launch past its account's limit waits in line, taken
  by its own process"); it keeps "`ring`'s bells beside their subject" alone, and its probe "2 rows" counts 1 once the
  row below closes.
- **R03 § first row** ("One account never queues, while machine-status says its launch will"): "Blocked on the
  operator" is stale; `ded477040` closes it (its re-test at the landing).
- **`docs/specs/roadmap.md`'s R03 line** ("DECIDED 2026-12-17: it queues"): landed by `ded477040`, marked done.
- **R16, the sequence table and § R16's header:** "next r16f" → "next r16h" (r16j, then r16h, then r16i or r16f);
  "20 rows" → 18 after this landing; `r16j, <date>: a hold is its own` named among R16's landings.
- **R16 § "A campaign's delete leaves its hold on the book, at both doors":** struck at this landing, its close
  narrowed and said so: tagged "Chain r16f" (it is r16j's); its "restated by every `reshare`" is wrong (`reshare`
  restates its own campaign's ceiling alone); its root "a delete releases its hold in the same write" lands as "in the
  same act": a second append, on the account's book, after the tombstone; its re-test reads "after a delete, the book
  holds no open ceiling naming the campaign"; and what keeps a ceiling open by design is named beside the strike: the
  step door (history, behind `ceb9298d6c14fd05`), a reset (reads no ledger) and every ceiling filed before this
  landing (the desk's 4 and the box's count, § Lander's checks), each inert (§ Decided).
- **R16 § "A hold's id spells its ledger's place":** struck at this landing; its re-test as § ROWS IT CLOSES words it.

## Report (`report.md` on `out/r16j-report`, in common.md's form)
- Open with this brief's checklist, each item `TAKEN` or `NOT RUN: <why>`; then the census output.
- Per link: its commit, +added/−deleted under `promptpotter/` and in test code, `test_lines` / `test_facts` before →
  after; keys (all unmoved, printed); probes before → after.
- **CHANGELOG:** none. An open dead ceiling is inert (§ Decided), so neither link changes what a user sees.
- **Ledger lines for the lander, verbatim:** both rows struck; every cell § Stale ledger cells names, reworded. R16's
  header and the sequence table's R16 row recount rows (`906c28cbb`: 20 → 18, or the count after every chain's
  report) and name `r16j, <date>: a hold is its own` among its landings.
- Appendices: "Rows closed", "Rows to file" (full text, root and owner), "Symptoms".

## Symptoms demand
List every smell you read in the files you own (def, what is wrong, fixed in which link) and every one elsewhere
(`file:line`, its root `Rnn`, an owner chain id).
