# Refactor arcs — sizing, landing, reviewing, stopping

A refactor arc closes a root of [`../specs/code-debt-cleanup.md`](../specs/code-debt-cleanup.md) and its rows in the
order of [`../specs/roadmap.md`](../specs/roadmap.md), whether run by a person or by agents.

## Size

- **A link is one decision**, with any number of mechanical sites and a few hundred changed lines at
  most; a bigger one is split before dispatch. A chain of links is one session, ordered by mechanism,
  root first; deletions (a second door, a shim, a dead field, a test the charter rejects) go before
  reshapes.
- **A census comes before the briefs.** Every holder of each fact a link touches is listed repo-wide;
  a row whose holders reach past the link's files moves the link's edge or waits for the chain that
  owns them. A row filed in passing names its root.
- **Scope and every decision are settled before the first build.** One that surfaces mid-arc is asked
  before the next build, never built ahead of the answer.
- **An arc owns its files.** Arcs that run together touch disjoint files, or name the one they share;
  arcs whose files overlap run as a chain, each link off the previous tip.
- **A brief names its changes; everything else equals main**: the wire, the optimizer treatment digests
  and decisions ([`offline-run.md`](offline-run.md)), the served responses, the feed subject each read
  names. Renaming a top-level binding, a local or a module moves no behaviour key; a refactor of code no
  straight run reached, or of a definition such code reads, re-keys its optimizer once, and so does
  renaming a class, method or field it spells. A named change whose root needs a mechanism outside the owned files is cut and filed as a row,
  never built in.

## Landing

- **An arc joins its landing (`batch/<n>`, the chains of one census) on proof, not review**: the full
  gate green on its tip plus the brief's equals-main checks, both by one
  `gate.py --against <main's sha>` ([`offline-run.md`](offline-run.md) § Proving parity).
- **A landing on main pushes only a commit CI passed**: the push gate runs nothing on the desk and
  reads the CI workflow's newest run on the pushed sha (`scripts/gatehouse/doors.py::_ci_of`), whose Linux and
  two `windows` jobs cover both platforms (`gate.py --platform-bound suite|legs`); anything but `success` refuses.
- **A row that moves a treatment digest lands with the chain that owns its file**, with decisions and
  requests equal to main, before the next paid run.
- **One independent review covers each landing before main.** One fix pass on the batch branch fixes
  every INTRODUCED finding; each PRE-EXISTING one becomes a ledger row under its root; no second review round.

## Review

- **Read-only, and given the briefs and the landing's diff against main**, never a builder's report;
  a link that adds a mechanism gets a deep read, a pure deletion a re-grep of the holders.
- **Every changed capability gets a five-door row** (CLI, `/potter-run`, `embedded_run`, REST, webapp),
  each reached or named a carve-out.
- **It finds, ranked:** behaviour the brief did not name; transition code (a shim, a bridge, a reader
  of two shapes); incomplete excision, a superseded mechanism's facts included; a test the charter does not
  admit; edits outside the owned files; stale docs and colliding names; a shallow module (a seam needs
  something that actually varies).
- **Each finding gives** file:line, the defect, a concrete failure scenario, INTRODUCED or PRE-EXISTING
  (`git show origin/main:<path>`), and for INTRODUCED the invariant it breaks and the code shape that would hold
  it. A fact "green with its code deleted" is a finding only where the charter admits the fact at all; otherwise
  it is a deletion.

## Fix passes and stopping

- **A fix names each finding's invariant and holds it by the code's shape**: the wrong state made
  unrepresentable, or a check at its one choke point. A test is added only where
  [`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § When a test exists admits one; "reverting the fix
  fails it" is no reason.
- **A link that replaces a mechanism deletes the facts that pinned it.** Its census lists them beside the holders,
  and the link's test lines and facts (`complexity_ledger.py` rows `test_lines`, `test_facts`) fall with the code
  they pinned.
- **The holdout is never the chain's** ([`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § The holdout). A
  code chain never edits what a journey asserts, a `Leg` row or knob in `scripts/offline_run.py`, or
  `equals-main` (`scripts/gatehouse/`, `scripts/gate.py`); it re-points a call there only in a hunk its commit body
  names. It deletes only the facts its brief's census lists. A chain that needs a new
  scenario stops and reports, and the orchestrator briefs the scenario apart, to land first. A review flags any
  other hunk there, and the lander refuses the arc.
- **One fix pass per batch, and one on the merge of arcs that conflict** (`git merge-tree` names the
  conflicts), never parallel passes that collide again at assembly.
- **A build that fails its proof twice stops the arc**; the operator cuts or re-scopes it. A mechanism
  whose every fix finds a new state is cut back, not hardened.
- **A stopped arc's tip is tagged `salvage/<id>`**, annotated with what its reviews found clean and what
  must not be ported; later arcs port from it piece by piece, and the last link to land deletes it.
