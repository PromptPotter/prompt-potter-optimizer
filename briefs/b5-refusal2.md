# b5-refusal2: the dock reads how a claim ended, and a refusal has one home (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `935d07f6f`. b5-node, b6-definition and b6-seat run beside you, and none touches
your files.

**Design.** `briefs/refusal-design.md` §§ 3–5 (links 3 and 4). Links 1 and 2 landed at `4f414cd26`: a cycle's
`RunAdmission.refused_with` serves its last claim's filed refusal (`holders.py::refused_path`). Read `git show
4f414cd26 --stat` first.

**Operator decision (11-29).** The job's refused file is the one home. A cycle refused more than 7 days ago reads
as never run, with Start offered.

**Links.** Each link is one commit.
3. **The browser.**
   - `webapp/lib/derivations/run-phase.ts::ACT_CONTROL` goes; `actText` spells `act.kind`.
   - The run dock (`webapp/lib/hooks/useRunControl.ts`) words `admission.refused_with` through `refusalText`,
     beside the next act's refusal it words today.
   - `webapp/components/searchpoint/SteerForkPanel.tsx`: "Confirm steered fork" is disabled while the fork
     preview serves a `refusal`, and the panel words it. Closes "A fork's Confirm ignores the refusal its preview
     serves", whose re-test is a vitest.
   - Closes debt "A browser act's control word is a local Record".
   - Not this chain: "The run dock names no act a refusal bars". `RunAdmission.of` nulls `offers` when it
     refuses, so that row's root is server-side. It stays filed.
4. **One home, not two.**
   - `jobs/launcher/opening.py::Opening.__exit__` stamps only an admitted run's raise. A refusal before admission
     is the job's refused file alone.
   - `run_stop.py::run_end` loses `admitted=` and `_UNHELD`.
   - `domain/phases.py::StopReason.NOT_ADMITTED` and its `STOP_REASON_INFO` row go.

**Old code. Each item reaches 0 by def:**
- `ACT_CONTROL` and its seven kind entries;
- `NOT_ADMITTED`, `_UNHELD`, `run_end`'s `admitted` parameter.

**Data.**
- **Link 3:** none.
- **Link 4:** `not_admitted` leaves `StopReason`, so a ledger carrying it stops loading, and its campaign is wiped at
  landing. The wipe is accepted (b6-shared).
  - Say so in the commit body as a RUN wipe.
  - Run `land-data --dry-run` against the offline world's home to show the landing drops what it must, and
    nothing else.

**Owns:**
- `webapp/lib/derivations/run-phase.ts`, `webapp/lib/hooks/useRunControl.ts`, the dock component that renders
  `noneReason`/`stopNote`, and `webapp/components/searchpoint/SteerForkPanel.tsx`'s Confirm;
- `application/jobs/launcher/opening.py::Opening.{__exit__,_stamp}`;
- `application/run_stop.py`;
- `domain/phases.py::{StopReason,STOP_REASON_INFO}`'s `NOT_ADMITTED` row only;
- their tests.

**Not yours:**
- `mint.py`: a minted cycle's `Opening.owns` call stays, and only what `__exit__` stamps changes;
- `admission.py`, `holds.py`, `domain/hierarchy.py` (links 1 and 2 are landed).

**Done when** (each fails at BASE; today's count is in brackets):
- `git grep -nwE "job_status|launch_preflight|ACT_CONTROL" -- promptpotter webapp/lib webapp/components tests scripts | wc -l`
  is 0 [2].
- `git grep -nE '"(start-run|set-limits|verify-candidate|mint-campaign|fork-cycle|submit-arms|revoke-api-token)":' -- webapp/lib/derivations | wc -l`
  is 0 [7].
- `git grep -nE "NOT_ADMITTED|_UNHELD|not_admitted" -- promptpotter | wc -l` is 0 [6].
- `git grep -n refused_with -- webapp/lib webapp/components | grep -v generated | grep -v __tests__ | wc -l` is
  at least 1 [0].
- **Sizes** [now]: `run-phase.ts` ≤ 62 [74], `useRunControl.ts` ≤ 90 [88], `run_stop.py` ≤ 150 [156],
  `phases.py` ≤ 888 [892].
- **Behavioural:** after a refused Start, the dock shows the refusal's words from `refused_with`. A vitest shows
  it.
- Every leg is unmoved except the wipe. The full gate is green.
