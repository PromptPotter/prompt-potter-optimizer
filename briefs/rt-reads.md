# rt-reads: a start reads each file once (R37)

Base: `d2137b2f11` on `origin/base/roots3`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-start-report.md`.

**The symptom, measured by rt-start.** One start reads the dataset's bank nine times, a route's ceiling eight times, `task.md` seven times; `tenant_dataset_store.py::put_bank` alone reads the whole bank three times by way of `wiring.py::_session`. A preview at the terminal did not end in its timing script: find out why first, it may be a hang a user meets.

**The root.** What a start needs from disk is read once, where the run is bound, and handed on. A second reader takes it from that one place. No new cache beside `derived` (`store/`), which already serves "read once per change": either a read goes through it, or its caller already holds the value.

**Links, one commit each:** 1 the census (which door reads which file how often, a table in the report) and the preview's hang; 2 the bank; 3 the rest by what they cost.

**What must hold.** A file changed between a preview and its start is seen by the start. A resume reads what is on disk at the resume. Two accounts never share a read. Lines end below zero.

**Proof.** Openings and processor seconds of `new --preview`, `new` up to the first answer, `resume` and the page's first open, before and after, on one box, median of five, base and tip in turn.
