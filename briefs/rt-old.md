# rt-old: an old run stays, listed as old, and never stops an update

Base: `c37e5fb877` on `origin/base/roots37`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/decisions.md` § 0011, `docs/operations/persistence-and-state.md`, `tests/CLAUDE.md`, and first of all, whole, `git show origin/out/rt-tryold-report:report.md`: the trial this builds. Its code is `origin/wip/rt-tryold`.

**The operator's word, 28 December:** old runs stay, marked as old. So § 0011's "run data that does not load refuses the landing until `--reset` drops it" ends here.

**The form, as the trial proved it.** The landing keeps its proof: without it, 12 of 26 renamed record kinds changed a page or an export without a word. A run with one file that does not load is set aside WHOLE, its L4 runs with it, and the landing goes on. It stays listed, says one plain sentence when somebody opens it ("made with an older release, this one does not read it; its folder is …"), can be deleted, and gives no number to anything. Accounts, datasets, uploads, the money book: not a byte moves; those that do not load refuse, as today.

**What the trial left for you.**
1. **Seven special readers are too many.** The root is that a set-aside run is still a campaign with an address, and that only the campaign store should know which folder it lies in. Make the store say it once, one state the manifest's reader answers ("older release"), and see what the dispatcher, the id lookup, `evidence` and the bench's origin pairing still need. Each one that remains is named in your report with the reason. If the store cannot carry it, say what you tried.
2. **The judge first**, as its own commit: `offline_run.py::reset_released`, `tests/edges/test_landing.py`, `journeys/test_landing.py` state "set aside, listed, every kept file byte for byte". You may not write the judge of your own change: the statement above is the operator's side's; write it down as given and change nothing else in it.
3. **What goes, in the same commit as the form:** `reset.py`, `--reset` on every verb and in `deploy-linux/update.sh`, its passages in the README, in § 0011, in root `CLAUDE.md`, in the skills. `git grep -n -- '--reset'` ends empty but for git's own.
4. **The command log and the box log** that do not load are put aside and begun anew, with one line that says what is lost; the trial's table says what that is. A comparison whose record goes with it: say so in that line.
5. **The sidebar row last, its own commit:** "older release" and Delete, on the row that exists for an unreadable run. Pictures before and after, desktop and phone. The page looks the same otherwise.
6. **Disk:** what a set-aside run weighs, and that `reclaim` counts it.

**Dies if:** the package does not end at least 150 lines and 5 forms smaller, or a run that loads is ever set aside.

**Try it on** data folders of `v0.9.2` and `v0.9.3` made as the trial did, twice each: the second landing moves nothing. One folder with an own dataset, an upload, a coupon and a comparison.

**Rules.** No line in `CHANGELOG.md`. No optimizer's request, decision or key moves; the landing key does. No migration code: nothing rewrites an old line. Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 80 lines.
