# un2: one candidate, one round, one node

Base `6aa3c724c` (no ancestor of `release/next`; the rules name it). `origin/main` is dated Fri Dec 18 12:00:05 2026 +0100. Tip `f61fddcb7` on `arc/un2`, five commits.

**Needs the operator's eye: one visible edge, the one R8 names.** An old link to a node the served pipeline does not hold falls back to every node's rows; it used to show the first model's price card there and now shows none. Built because the stub orders R8, whose fix is this gate. To refuse it, drop `f61fddcb7` alone.

| finding | built | webapp −/+ |
|---|---|---|
| R4 + S7 | `b0b35e1ad`: one `DocumentAt` in `lib/types/selection.ts`; `useSearchpointCopy` goes (S7's shape: its one user read the round twice) | −130/+74 |
| R1 + S2's `useSearchpointRead` | `35c5f0bde`: `useRound` answers `{ unfiled, read, arms }`; `candidate-search-point.ts` goes, `servedArm` moves to `search-point.ts`; `armSpec` is the one shape of a copied spec | −221/+102 |
| S2's `useVerify` | `12f6509ac`: `VerifyAction` reads the dashboard; the last arm match with a verification wins | −36/+8 |
| R7 | `50138f732`: `onApply` alone says editable; `EditSubject`, `writtenIn` and `readOnly` go | −33/+8 |
| R8 | `f61fddcb7`: `NodeSchemaReading.capabilities`; the prop goes from four levels | −25/+8 |

Net `webapp/` −430/+185 = **−245** by the whole diff. `promptpotter/`, `tests/`, `scripts/`, `docs/`: no line. No test added, changed or deleted. No `CLAUDE.md` or spec named what moved.

S2 says NodePane's config must stay memoized, R1 says it need not. It is not: both editors key on content, and a typed steer edit survived a live run's feed.

**Gate.** `--web` at the tip: 6 checks green. `--changed` at each commit: 27 of 28 green, `surface-ledger` red with `package_lines` 112724 against 112723. The untouched base reads the same 112724.

**Pictures**, tip against base, both freshly taken. Light 60, 56 equal; dark 50, 48 equal. The six others are noise:
- `steer-1440`, `self-inner-1440`, `self-1440-dark`: 19, 14 and 1 pixels.
- `steer-start-1440-dark`: the dialog scrolled about a pixel; the base does the same between its own takes. 14 more takes of the steer dialog at each build were identical.
- `ask-1440`, `ask-price-1440`: which of the kit's two simultaneous check-ins is listed first.
- `live` and its films were not compared: two live runs are never the same run.

**Presses.** A script over the laid stage, 19 scenes and 140 steps, compares the page's text, each field and button, what was copied and what was sent. 138 equal at the tip; the 2 others are the R8 edge.
- Reached: every copy choice, with and without cells; flips; verify and stop; steer with a prompt, a snippet version and a config edit; a pin of another campaign; an inner run's copy and flips; reload with a pick; the node view under a run and a check-in; "What X ran". `snippet_versions` go out byte for byte.
- Commands were recorded and stopped before the server. Filed and running verifications and the one library snippet were laid over the served answers.
- On a run in flight at each build: a steer edit stays through its round's filing; the node view passes through the same three states.
- Not reached: steer, fork and verify on an inner run's point; a drag of a snippet; a pipeline of several target model nodes, which the stage does not hold, so that case of R8 rests on the code.

**The kit.** `box.html` is missing from `briefs/stage/`, so `box` answers 500; I took it from `out/us1-report`. Two live runs started at once over one stage collide on their label.

**Trailer.** Each commit also carries a `Claude-Session:` line, as the base's do.

**Rows to file:** none. **Seen and left:** `SteerForkPanel`'s comment that a fresh `{}` re-seeds `NodeConfigEditor` no longer holds (it keys on content).
