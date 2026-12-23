# h1d-2: links 3 and 4 are finished and proven; no stat walk on a clock is left

**To land:** `arc/h1d-2-2` (2241100df), two commits on `f3116ccae` (`arc/ln7`), which is not on release/next. **Not `arc/h1d-2`:** it misses a `family.yaml` or `dataset.yaml` put at the datasets root, which base frames. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

| Link | Commit | `promptpotter/` | `package_lines` |
|---|---|---|---|
| 3. a version names its writes and its instant | 0ffe4e506 | +84/-40 | 115622 → 115666 |
| 4. both streams wait on them | 2241100df | +134/-73 | 115666 → 115727 |

`test_lines` 17536, `test_facts` 240, unmoved. No fact, step, wipe or paid call.

**Throwaways (Linux), base → tip**

| | Base | Tip |
|---|---|---|
| write to feed frame, idle stream | up to 2 s | 0-8 ms |
| append to tail frame | up to 0.5 s | 3-8 ms |
| sign-out, block, grant cut: stream ends | 1.0 s (2 s tick) | under 5 ms |
| token revoked by its own account | 1.0 s | 2.0 s (the floor, after the command's own frame) |
| idle minute, 10 feeds and 10 tails | 1.98 s CPU, 300 feed reads | 0.000 s, 0 reads, 0 wakes |
| 19 appends a second | 0.49 feed frames/s, 0.60 s CPU in 20 s | 0.49 frames/s, 1.03 s CPU |

Every write in appendix B was framed with no second write. Clients dropped: `len(io._WAITS)` is 0.

**Look at these when landing**
- **Busy tail costs more:** it reads per append, not twice a second. It has no floor, as briefed.
- **Outside Owns:** `oidc.py::OIDCSessionStore._path` is now `path_of`, so the session's filename keeps one spelling.
- **Past the brief:** the feed listens for each cycle's inner tree before it exists.
- **One frame base serves is not served:** a definition directory made by hand waits for the next wake (decision 11).

**Gate** (`--against f3116ccae`): 33 checks green (8 of them unchanged since green). `equals-main`: 107 legs unmoved, `potter/resumed-tail` among them; five of capo's gated/interrupted legs print `derived UNMOVED` alone.

**Keys.** `--digests`, landing and behaviour keys equal. `SERVED_CONTRACT` `eb8628cd0a8e65ad` → `cdeae29f2758a1e2`, by `CycleEventsParams`' last sentence alone.

**Not run:** Windows and macOS; `claim_default` with a stream open; the `_settled` / `_task_result` cost for the proposed h1g row; link 4's own `--changed` gate (the full gate covers it).

## Rows closed
- **A change is found by a stat walk on a clock, never announced** (struck in link 4's commit)

## Rows to file
- **A command's read folds two deaths nothing names** (h1d-2, 12-23; r24k's remainder): `read_params.py::CommandParams.folds` puts a filer's death (the command's status) and each job's `JobRegistry.in_flight` in `unmarked` with no `marks` or `until` for the filer's. Neither stream folds them, so no page waits on them; a wait on this read's `logs` alone would miss a filer that dies unsaid (read, not run). Root: a filer's death gets a write, as a job's END has. **Re-test:** a wait on `CommandParams.folds(...)`'s logs returns when the filer is killed.

## Symptoms
None new.

## A. Every input of both streams: who writes it, how the wait hears it
| Input | Writer | Heard by |
|---|---|---|
| a store's ledgers, campaigns, archive home, charges | `CampaignStore`, archive, charge book | the stamp's two files (`io.py::stamp_files`) |
| a definition its campaigns name, or offered | an operator's hand, `write_own_definition` | the files read, and each `family.yaml` / `dataset.yaml` that could stand above, the datasets root included |
| a job held, its stage, its end, a swept death | `JobRegistry`, `reaper.py::sweep` | the box log's line |
| a run that stops beating | nobody | `until`, the beat's edge (`run_state.py::_beat_edge`) |
| an inner tree appearing | `io.py::make_workspace` | its own path, at the nearest level that stands |
| account state, drafts, preferences | command log, `DraftStore`, `UserStore` | the account's stamps |
| a landing; a deploy taken, or its end | `landing.py`; `stamp_deploy_hold`; `sweep_deaths` | the jobs directory's stamp |
| the exhibit on or off | the reader's `user.json`; the host's campaign | that file, the campaign's stamp (`exhibit_marks`) |
| the sign-in | revoke, sign-out, grant, block, account row | the session's or tokens' file, grants, blocklist, both `user.json` |
| the sign-in's expiry | nobody | `until`, the session's `expires_at` |
| the tail's lines, and its landing | the run's append; `landing.py` | the ledger; the landed stamp |

Heard only at the next wake: a definition directory made by hand; the host's first sign-in while the exhibit is followed; an exhibit dataset the host adds back by hand. A host embedded outside `deaths_swept` hears a death at the beat's edge, not at the death.

## B. Frames checked, base and tip
- **Feed:** ledger append, preference, draft, definition edited, replaced, deleted and restored, definition directory removed, `dataset.yaml` layer added and removed in the family directory, `family.yaml` and `dataset.yaml` added and removed at the datasets root, `defaults.yaml` edited, inner store appearing, another process's run starting and killed, deploy taken and refused, campaign deleted, exhibit append, exhibit switched off and on.
- **Expiry:** the stream ends 0.013 s past `expires_at` (base 0.65 s).
- **Wedged run**, freshness cut to 5 s: framed 5.0 s after the last beat (base 6.9 s).
- **Write under a threaded read:** framed next with no further write. This row, the idle and busy rows and the sign-in rows ran before the datasets-root fix, which touches only `definition_places`; the other definition, exhibit and delegate rows ran again after it.
- **Exhibit archived:** its tail ends and its subject goes, on both sides.
- **Frame lists differ in one place:** during a campaign's deletion base also framed the inner store mid-delete; the tip framed `store:` and `account`.
- **`listen` on the loop:** 1.1 ms for 200 paths, 12 ms for 2,000.
- **304s:** six reads (hierarchy, steps, subtree, dashboard, evidence, dataset cells) over a finished potter campaign answer 200 and 304 alike at base and tip after an append, a preference, a draft and a job start. This ran on the suite's 24-row campaign, not on the `potter/resumed` leg's home the brief names.
- **Nested leg:** the 68 archive file names and the 113 keys in them are equal at base and tip. I did not recompute the 21 seat `cell_key`s one by one.
- **`definition_layers`** of the 3 install and 21 research definitions: equal.

## C. Shared defs touched
`FoldedLogs`, `store_version`, `account_version`, `machine_version`, `definition_version`, `producer_stamps`, `CommandParams.folds`, `Caller.still_signed` and `still_carried` (now `SignIn | None`), `identity_of_carrier`, `OIDCSessionStore.path_of`.

## CHANGELOG line
A page shows a change as it is written, and an idle page asks for nothing.
