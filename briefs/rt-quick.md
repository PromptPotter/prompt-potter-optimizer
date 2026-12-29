# rt-quick: a process loads what it uses, a closing cycle reads one number

Base: `4af1e7926c` on `origin/base/roots52`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-slow-report.md` § R5, § R6. Its probes stand in `origin/wip/rt-slow` under `probes/`. Work on `arc/rt-quick`.

**Two roots of slowness and one fault beside them, each measured once and to be measured again first.** Build one only where the gain shows on one machine, at least three runs before and three after; where it does not, say so and build nothing.

1. **Every process imports the whole program.** A read-only verb takes 0.9 to 1.4 s, a server start 1.7 to 2.1 s, the chat host's door 2.0 s. Find by `python -X importtime` which module drags in what, and move the import to where the thing is used by its shape: a table of verbs that names its handler's module, a door that builds its types at the first call. No lazy-import helper, no `__getattr__` tricks, and no import hidden in a function only to win time where the module's own place is wrong: then move the code. `--help`, a read verb, `new --dry-run`, server start and the first chat-host call are the five figures.
2. **Closing a self-optimization cycle folds every inner run's log for its spend** (`application/runner/entry.py::close_cycle`, 3.5 s at 200 inner runs). The account's charge book holds that sum already: read it there. The two figures must be equal on a home with inner runs that were killed, cancelled and still open; show it. Another chain works in `runner/entry.py` at its end-of-run line: touch only the spend's reading. A third one splits `infrastructure/store/read_model.py` and moves `store/user_store.py`, `visit_records.py`, `private_root.py`, `outbound.py` and `app_visits.py` into `infrastructure/identity/`: do not edit those files or `layout.py`.

3. **One answer in about 40 cold server starts is a 500** (`MockValSer`, on the first list a server serves; also sighted in `docs/operations/gate-readings.md`): a model used before its class is complete, while two threads build it. Making the types at the one place that needs them first is the same root as 1. Find which model, and make the sighting impossible by its shape, not by a retry or a lock around a call. If you cannot reproduce it and cannot name the model, say so and change nothing for it.

**Beside these,** if a measurement on the way shows another slowness, go down to its root and write it in the report with its numbers; build it only if it is in a file you own here and its fix makes the code smaller.

**No new cache.** Nothing on the page looks different, no key moves, no request changes.

**Size.** Package lines no larger than the base.
**Rules.** No line in `CHANGELOG.md`. No new test. No migration. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-quick-report`, at most 45 lines): the table before and after; what you did not build and why; lines + and −.
