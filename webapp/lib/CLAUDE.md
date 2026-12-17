# webapp/lib — CLAUDE.md

A module lives by what it IS: `api/` the wire, `state/` one provider or store per file (a display preference is a field of `view-state.ts`'s device scope; every stored key is one `storage-keys.ts::STORAGE_KEYS` row, prefixed `promptpotter.`), `derivations/` a pure reading of served data, `hooks/`, `types/`. A context one surface alone consumes lives in that surface.

## Display-data sources

**One source per data class.**

| Surface | Reached by | Sole source for |
|---|---|---|
| `dashboard.json` | `lib/state/poll.tsx` → `useViewedDashboard()` | in-flight `current_round` + `rounds[]`: the candidates' bars and the SPEND breakdown |
| `/hierarchy` | `lib/hooks/useRegistry.ts` | every surface that lists, switches, docks or heads a run |
| `/hierarchy/{address}` | `lib/state/lineage.tsx` | the genealogy at any depth, a campaign's at its own address (`ids.ts::campaignAddressOf`), an inner run's never carved from its outer's; a moment moves the viewed campaign's read alone, every other campaign's is read at its head |
| `/campaigns/{id}/cycles/{id}/rounds/{n}` | `lib/hooks/useRound.ts` | the round, filed or not yet (`RoundView.unfiled`); `round_NNNN.json` only as raw text in Files |
| `…/rounds/{n}/audit` | `lib/hooks/useRoundNodes.ts` | per-node LLM I/O |
| `/datasets/{name}/cells` | `lib/hooks/useCells.ts::useCells` | every list of measured cells |
| `/campaigns/{id}/pipeline?at=` | `lib/hooks/useConnector.ts::useConnector` | every config row, model chip, lock glyph, provenance badge (I9) |
| `/workspace/archive/datasets` | `lib/api/reads.ts::archiveDatasetsRead` | every dataset an archive pass may be scoped to |
| `POST /head-to-head/price` | `lib/api/reads.ts::headToHeadPriceRead` | a head-to-head's price before Start, re-asked per plan |
| `/auth/api-tokens` | `lib/api/reads.ts::apiTokensRead` | the account's tokens and the scopes a new one may carry |

- **No stitch**: never merge in-flight with historical or fall back to a round file; where two are one series the SERVER merges.
- **A prop names WHICH campaign/round, never WHERE to read**; provenance is the served `source`, never a client diff.
- **Join arms on `reading.arm.key`; key entries on `address`, never `facts.individual`.** `reading.election.selected: false` alone says nothing: ask `reading.election.held`. The sidebar follows no successor pointer. <!-- probe: git grep -cE "superseded_by" -- webapp/lib/hooks/useRegistry.ts == 0 -->

## A wire shape is GENERATED — never hand-declared

**Every response type comes from `lib/api/types.generated.ts`**, imported through `lib/api/types.ts` alone. **A closed set and its words belong on the server** (`promptpotter/shared/worded.py::Worded`), never a local `Record<…, string>`; a composed line is a served `Said` row. <!-- probe: git grep -cE "^const [A-Z_]+(_(LABELS?|TONE|ADVICE|NAME|CONTROL|WORDS)|_SOURCES): (Readonly|Partial)?<?(Record|Set)" -- webapp/*.ts* <= 3 --> **A read's URL fills its served route** (`READ_ROUTES`, generated from each `ReadParams.route`) through `api/reads.ts::readUrl`, which types its slots; no path is spelled beside it but `/health`'s, the public probe no session row serves, which the banner and the About tab read once a page load and nothing polls; its built-page answer spawns git only when a stat it read moved (`promptpotter/application/webapp_bundle.py::webapp_bundle`). <!-- probe: git grep -cE "\$\{API\}/health" -- webapp/lib/api/reads.ts == 1 --> <!-- probe: git grep -cE "\$\{API\}/" -- webapp/lib/api/reads.ts == 1 --> **A command's sender is folded from the generated table** (`BROWSER_BODIES`: each browser kind's body form, read off its mounted route) into `api/commands.ts::commands`, which names no kind. <!-- probe: git grep -cE "Record<BrowserKind" -- webapp/lib/api/commands.ts == 0 --> <!-- probe: git grep -cE "\$\{API\}/commands/" -- webapp/lib/api/commands.ts == 1 -->

## Viewed identity — one address (CyclePath)

**"What am I looking at?" is `viewed`, owned by `lib/state/workspace.tsx`; no surface keeps a second or re-derives a hop**, and a surface reads `useViewed()` and the address's other slices itself, never a callback handed down; the writers (`navigate`, `setViewKeys`, `pickCandidate`, `openView`…) are module functions, and `WorkspaceListener` is the one mount that reads the hash. Display re-roots to the LEAF hop; ingest and Files stay on the ROOT. A command is addressed by the whole path; whether a kind acts on an inner run is the server's. **The deep link is the whole address in the HASH** (a static export has no SPA fallback), spelled in `Subject`'s hierarchy grammar (`address.ts`), and the view keys (round, sample set, observe, lens, tree, metrics, overlap, cost, spend) ride it as `;name=value`, written through `workspace.tsx::setViewKeys` alone; `ids.ts::encodeCyclePath` is also the server's `?descend=` format, byte-exact. **The one candidate pick is `workspace.tsx::usePick`**, its one writer `workspace.tsx::pickCandidate`. **The subjects read beside it are the address's pins** (`address.ts::Pin`: an address under its own lens and samples, `;pin=` once each, in roster order), their one writer `workspace.tsx::pin` (a re-mask replaces its pin in place, so it keeps its ink), their one evidence-key minter `api/reads.ts::pinSubject` (a line's pin reads its leader, the cycle the listing says it runs on), and Leader's one read of [origin, point, …pins] `hooks/useLeaderEvidence.ts::useLeaderEvidence`; one 95% band per channel, a bar-chart channel declared once in `components/candidates/series.ts`.

## Reads and failure

- **No read asks on a clock: the server says what moved.** The cache subscribes once to `GET /feed` (`promptpotter/application/cycle_reads.py::feed_frames`), opened and closed with the signed-in identity alone (`read-cache.ts::adoptIdentity`, I5), and a read in flight marks its pane `aria-busy` (`state/busy.tsx`); a descriptor names the `subject` that moves it and its answer says the versions it stood on (`FEED_VERSIONS_HEADER`), each a `cycle_reads.py::FeedVersion` that only moves forward; a frame re-asks every mounted read whose subject it starts and whose answer stood behind it, and one that came while the read flew re-asks it once it lands (`read-cache.ts::moved`), a view column off screen mounts none (`components/shell/Views.tsx`'s `<Activity>`), and a write names no read: its ack names the versions it produced and answers once the reads behind them stand there (`read-cache.ts::reached`), so "applied" is the served state and a second press meets the first in flight. The one clock left is a failed read's retry (`RECONNECT_POLL_MS`); no provider mirrors the cache. <!-- probe: git grep -cE "setInterval\(" -- webapp/lib/*.ts <= 1 --> **Two live channels, the account's feed and the viewed cycle's tail (`useCycleEvents`), and one history channel**, no SSE join; both live channels open through `live-stream.ts::openLiveStream`, which reopens a refused stream on that beat and holds neither while its tab is hidden (`visibilitychange`). <!-- probe: git grep -cE "new EventSource" -- webapp/*.ts <= 2 -->
- **Every read rides `useRead`, named by one descriptor in `lib/api/reads.ts`**; no hand-rolled fetch. <!-- probe: git grep -cE "fetch\(" -- webapp/components/*.tsx == 0 --> **Every write rides `useCommand`**, its sentence `operatorMessage(e, kind)`.
- **A bare `catch` is the bug**: branch on `failureKind(err)` and `failurePasses(kind)`, never a status literal. **`gone` (404) is terminal and stops the retry** (I7). Failures are reported with ids only, never measurements or prompt text.
- **Never render "verified" while `BRAND.verification` says `self-declared`.**
