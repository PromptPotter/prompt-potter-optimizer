Findings on the web app at `572ef9c71`, by two readers each: the first found it, the second tried to break it; what stands here is the second one's word. Paths without `webapp/` in front are under `webapp/`.

## R1. One served arm of a round (`ServedArm`: `prompts`, `resolved_params`, `reading`) is copied into two page types and handed out through three accessors and two hooks before anything draws it.
- **verdict:** CONFIRMED
- **why:** Every named site opened. `ServedArm.reading` is non-null in types.generated.ts, so useRound's `cfg`, `start` and `reading` (useRound.ts:37-41) are null together. That makes the `shown_as` and `spec ?? { label }` branches (search-point.ts:44, 49) unreachable. NodeSurface reads `point` once, `point.origin_prompts` (NodeSurface.tsx:147). useSearchpointRead's `reading` has no reader: NodePane uses only `.cfg` and `.read`. MeasurementRun.tsx:92 looks up an arm it already holds as `c`. SearchpointDocument.tsx:76-87 and useSearchpointCopy.ts:21-27 build the same config off the same round. Nobody misses the layer: no test imports it, and a point that is not found is still null. An editor cannot lose its rows on a fresh object either: NodeConfigEditor.tsx:60 keys its base on content (`useStableContent`) and PromptFieldsEditor.tsx:77 on a JSON fingerprint. The other useRound readers (RoundFileView, NodePane's run section at :431) use only `read` and `arms`.
- **root_fix:** useRound answers `{ unfiled, read, arms }`. Callers use the existing `servedArm(arms, key)`, so no new accessor is needed; `cfg`, `start`, `reading`, the Map and both memos go. Delete lib/hooks/useSearchpointRead.ts, `CandidateSearchPoint`, `searchPoint`, `armSearchPoint`, `ObserveConfig` and `armObserveConfig`; `servedArm` stays. NodeSurface takes `prompts` and `overlay`. `searchpointCopyChoices` and `searchpointText` take the arm.

Keep these or something moves:
(1) Copied JSON writes `{}` for a null `prompts` or `resolved_params`, in the same key order (label, resolved_params, prompts). This covers searchpointCopyChoices, the MeasurementRun copy button and NodePane's `program`.
(2) NodePane's cut to the node's own prompt stays in NodePane, not in NodeSurface: a check-in's target edit replaces the whole map and needs every node's prompts.
(3) Test the arm for null, never `arm.prompts`.
(4) The title goes to NodeSurface's and SubjectDiff's label as its own prop.

The argument type of useSearchpointCopy belongs to the fourth root; land the two together and count those lines once.

Re-test: Leader (point, pin, round before its file), node view under a run and under a check-in, 'What X ran', steer panel before and after its round lands, and all four copy choices.
- **deleted:** 170
- **added:** 73
- **visible:** nothing
- **files:** ["webapp/lib/derivations/candidate-search-point.ts", "webapp/lib/derivations/search-point.ts", "webapp/lib/hooks/useRound.ts", "webapp/lib/hooks/useSearchpointRead.ts", "webapp/lib/hooks/useSearchpointCopy.ts", "webapp/lib/hooks/usePickedCandidate.ts", "webapp/components/node-surface/NodeSurface.tsx", "webapp/components/node-surface/NodePane.tsx", "webapp/components/node-surface/MeasurementRun.tsx", "webapp/components/searchpoint/SearchpointDocument.tsx", "webapp/components/searchpoint/SubjectDiff.tsx", "webapp/components/searchpoint/SteerForkPanel.tsx", "webapp/components/ingest/PipelineSetupSection.tsx"]

## R4. Which arm of which cycle a pane is about has four page types with the same fields, converted into each other on the way down.
- **verdict:** CONFIRMED
- **why:** All four types and every conversion are as described: SearchpointDocument.tsx:33-48, 82-87, 139-140, 148-149; selection.ts; useSearchpointCopy.ts:8-13; SubjectFlips.tsx:9-13, 68-69; ScoringInspector.tsx:14. VerifyAction, SteerForkAction and ScoringInspector have one caller each. `at.address` is a plain string there, so the `!address` checks at VerifyAction.tsx:62, 72 and SteerForkAction.tsx:18 never act. ScoringInspector reads the same viewed address, in the same render, that usePickedCandidate already read, so the pick and its address cannot part.

One correction to the after-shape: `SelectedCandidate`'s file cannot go. usePickedCandidate and useSearchpointCopy live in lib/, and `DocumentAt` is declared in a component that imports half the surface. The surviving type belongs in lib/types/selection.ts.
- **root_fix:** lib/types/selection.ts holds the one type (`DocumentAt`: address, round, arm, label), keeping its comment that it carries ids and a label, never a measurement. The declaration in SearchpointDocument.tsx goes, as do `SelectedCandidate`, `SearchpointIdentity`, `FlipPoint` and `flipPointOf`.

usePickedCandidate returns the type with the viewed address, its memo keyed on both. ScoringInspector passes it on. useSearchpointCopy takes `at | null`. SubjectFlips takes `before`/`after` as that type, with `key` becoming `arm` in `cellsOf`. VerifyAction, SteerForkAction and SteerForkPanel take `at` alone. Keep VerifyAction's empty-label check. `pickedAddressOf(at.address, at)` fits as it stands.

Land with the first root: both edit useSearchpointCopy and SearchpointDocument.tsx:79-87.

Re-test: verify, stop, and steer and fork on the viewed point, on a pin of another campaign and on an inner run's point; the flips card; reload with a pick in the address.
- **deleted:** 60
- **added:** 32
- **visible:** nothing
- **files:** ["webapp/lib/types/selection.ts", "webapp/lib/hooks/usePickedCandidate.ts", "webapp/lib/hooks/useSearchpointCopy.ts", "webapp/components/dashboard/scoring/ScoringInspector.tsx", "webapp/components/searchpoint/SearchpointDocument.tsx", "webapp/components/searchpoint/SubjectFlips.tsx", "webapp/components/searchpoint/VerifyAction.tsx", "webapp/components/searchpoint/SteerForkAction.tsx", "webapp/components/searchpoint/SteerForkPanel.tsx"]

## S7. 'This candidate, on this cycle' has five page-made types, and the document that reads it asks its round twice.
- **verdict:** CONFIRMED
- **why:** SelectedCandidate (lib/types/selection.ts), DocumentAt (SearchpointDocument.tsx:33), SearchpointIdentity (useSearchpointCopy.ts:8) and FlipPoint (SubjectFlips.tsx:9) hold the same ids under other names. usePickedCandidate reads the viewed address and drops it; ScoringInspector reads it again and adds it back. SearchpointDocument passes candidate={at} address={at.address} to both actions, whose address is typed nullable though it never is there. It calls useRound, and useSearchpointCopy, its one user, calls useRound again at the same address and round and builds the same cfg. LeaderPane passes DocumentAt already. SteerForkPanel uses only candidate.round, .arm and the address.
- **root_fix:** One DocumentAt {address, round, arm, label} in lib/types/selection.ts, since a lib hook returns it and lib must not import from components. usePickedCandidate returns it and ScoringInspector passes it on. VerifyAction, SteerForkAction and SteerForkPanel take 'at'. SubjectFlips takes DocumentAt, with before = documentAtOf(origin) and after = at. SearchpointDocument calls useCells before its at === null return and builds the copy choices in a useMemo off the cfg and reading it holds. Keep VerifyAction's empty-label guard and the comment on L4 inner addresses. Shares VerifyAction with root 2. Re-test: copy a searchpoint with its cells and with a failed cells read, hover a flip, verify, steer and fork from the pick, from Leader and from a pin.
- **deleted:** 78
- **added:** 40
- **visible:** nothing
- **files:** ["lib/types/selection.ts", "lib/hooks/usePickedCandidate.ts", "lib/hooks/useSearchpointCopy.ts", "components/dashboard/scoring/ScoringInspector.tsx", "components/searchpoint/SearchpointDocument.tsx", "components/searchpoint/SubjectFlips.tsx", "components/searchpoint/VerifyAction.tsx", "components/searchpoint/SteerForkAction.tsx", "components/searchpoint/SteerForkPanel.tsx"]

## S2. Six hooks stand between a read's descriptor (or useAuth) and its reader and only forward it, some with a field nobody reads.
- **verdict:** CONFIRMED
- **why:** All six opened. useActivePointer (useRegistry.ts:80-90): its three callers read only .read, and 'active' has no reader. useMachineStatus.ts is one line over useRead, with three callers. useCampaignPipeline (useConnector.ts:29-34) is called only at :44. useAuthGate (auth.tsx:131-144) has one caller, useCommand.ts:37, which never takes 'authed'. useSearchpointRead has one caller, NodePane.tsx:86, which reads only .cfg and .read. useVerify has one caller, VerifyAction.tsx:55, which looks up one key in each Map. No test or doc names any of them. useRead(couponRead()) and useRead(healthRead()) are already the norm. Two behaviours must be carried over. useVerify's Maps are last-wins over arms whose verify is set, so a plain find would take the first. NodePane's cfg must stay memoized, since useRound's cfg() mints a new object on each call.
- **root_fix:** Callers use useRead(activeRead()) and useRead(machineStatusRead()). useConnector calls useRead(campaignPipelineRead(...)) in place. useCommand takes refresh from useAuth and calls it when failureKind(e) === 'auth'. NodePane calls hooks/useRound at useViewed().address with a useMemo'd cfg and hands TargetProgram cfg and read; the comment on why the address comes from the workspace moves along. VerifyAction reads useDashboard(address) and takes the LAST arm match whose verify is set, in rounds and in line. Shares VerifyAction with root 7. Re-test: a 401 on a command re-probes the session, verify shows its running and filed passes, the node pane holds an edit while the feed moves.
- **deleted:** 118
- **added:** 40
- **visible:** nothing
- **files:** ["lib/hooks/useRegistry.ts", "lib/hooks/useMachineStatus.ts", "lib/hooks/useSearchpointRead.ts", "lib/hooks/useVerify.ts", "lib/hooks/useConnector.ts", "lib/hooks/useCommand.ts", "lib/state/auth.tsx", "components/shell/CriticalAlertBanner.tsx", "components/files/FileTree.tsx", "components/stage/Stage.tsx", "components/account/AccountUsageTab.tsx", "components/ingest/IngestConversation.tsx", "components/shell/JobsDock.tsx", "components/node-surface/NodePane.tsx", "components/searchpoint/VerifyAction.tsx"]

## R7. The prompt editor is told three times whether it may be edited: by `onApply`, by `readOnly`, and by a `writtenIn` subject nobody reads as a subject.
- **verdict:** CONFIRMED
- **why:** `writtenIn` is read once, as a yes or no, at PromptFieldsEditor.tsx:144, after the `!onApply` return at :132. I looked for a host that passes `onApply` without `writtenIn`, which would start sending snippet versions. There is none: NodePane.tsx:71-72 sets both on the same `draft`, PipelineSetupSection passes both, and SteerForkPanel.tsx:147-148 passes both; the other four hosts pass neither. NodeSurface.tsx:77 and 149-152 derive all three from `!onApply`. PromptWithLibrary has one host, and PromptFieldsEditor has one. So what is sent stays the same. This is a write path, so the send is what to re-check.
- **root_fix:** Delete `EditSubject` and `writtenIn` at every level. PromptFieldsEditor: `const readOnly = !onApply`, `const versions = versionsIn(next)`, and the guards test `!onApply`. PromptWithLibrary: `const editable = props.onApply !== undefined`. NodeSurface passes `onApply` as it got it and drops its own `readOnly`, but keeps `configReadOnly` (:78), which is another fact (the config rows may be edited through `onConfigChange` alone).

Re-test: edit a library snippet inside a prompt in a check-in and in Steer & fork, and see `snippet_versions` in the patch and in the fork preview's request; a read-only node still shows 'Prompt, as banked' with no drop target.
- **deleted:** 33
- **added:** 7
- **visible:** nothing
- **files:** ["webapp/components/node-surface/PromptFieldsEditor.tsx", "webapp/components/node-surface/PromptWithLibrary.tsx", "webapp/components/node-surface/NodeSurface.tsx", "webapp/components/node-surface/NodePane.tsx", "webapp/components/ingest/PipelineSetupSection.tsx", "webapp/components/searchpoint/SteerForkPanel.tsx"]

## R8. The model facts (`model_capabilities`) are carried down four levels to a config editor that already reads the very answer they are in.
- **verdict:** PARTLY
- **why:** What holds: the prop is a second path. NodePane.tsx:73 and :91-93 read `useConnector()` and pick by scope. NodeConfigEditor.tsx:57 reads the same answer by the same scope choice (`useNodeSchema(scope, null)`, then connector-state.ts:30). PipelineSetupSection reads the same one too.

What does not hold: that the steer panel and the folded views 'lose' the facts and should gain them. `pickedRoute` (node-config.ts:23-31) takes the first model row of all rows. Its `caps` are then laid on every model row, every effort row and every 'ignored by' mark (NodeConfigEditor.tsx:155, 174, 207, 214). Those hosts pass `node={null}`, so their rows can span several nodes, and the first node's model card and marks would stand on the others: false information, not a gain. Gating on `compact` would also leave the steer panel wrong.

The page already has the right gate, whether the editor is scoped to one node. All four hosts that pass no facts pass `node={null}` (SteerForkPanel.tsx:142, SearchpointDocument.tsx:120, SubjectDiff.tsx:28, MeasurementRun.tsx:169), and the hosts that pass them name a node.
- **root_fix:** `nodeSchemaReading` also answers `capabilities: rows?.model_capabilities ?? null`, and `NodeSchemaReading` gains the field with the comment 'absent = unknown, never no model supports it'. NodeConfigEditor takes it from `useNodeSchema` and calls `pickedRoute(rows, node === undefined ? undefined : capabilities ?? undefined)`: a route is one node's, so an editor over several nodes names none. The `modelCapabilities` prop goes from NodePane (its pick and both programs), NodeSurface, NodeConfigEditor and PipelineSetupSection. No flag, and the steer panel and folded views stay as they are.

Showing the model card in the steer panel is a separate proposal; it would first need the route picked per node.

Re-test: a target node and an optimizer node under a run, the same under a check-in, the single-node check-in, and the steer panel and the three folded views unchanged on a pipeline of several model nodes.
- **deleted:** 23
- **added:** 7
- **visible:** Nothing in normal use. One edge: when the address names a node the served pipeline does not hold (an old link), the node view falls back to every node's rows and today puts the first model's card and marks on all of them; it would show none.
- **files:** ["webapp/components/node-surface/NodePane.tsx", "webapp/components/node-surface/NodeSurface.tsx", "webapp/components/node-surface/NodeConfigEditor.tsx", "webapp/components/ingest/PipelineSetupSection.tsx", "webapp/lib/derivations/connector-state.ts", "webapp/lib/types/connector.ts"]
