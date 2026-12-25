Findings on the web app at `572ef9c71`, by two readers each: the first found it, the second tried to break it; what stands here is the second one's word. Paths without `webapp/` in front are under `webapp/`.

## A3. Nine commands and one read have a second name that only forwards to the first.
- **verdict:** CONFIRMED
- **why:** Read lib/api/account.ts:10-31, lib/api/ingest.ts:22-38 and lib/hooks/useMachineStatus.ts:1-8. Each body is one call to commands[kind] or useRead(machineStatusRead()) and does nothing else. grep over all .ts/.tsx, tests included, finds one component or hook calling each command name and three callers of useMachineStatus (AccountUsageTab.tsx:30, IngestConversation.tsx:234, JobsDock.tsx:21). The other presses already call commands[kind] directly (DatasetPickList.tsx:42, useRemoteModel.ts:46, useIngestFlow.ts:269, 465, 522).

Types allow it: CommandPayloads requires exactly the fields sent (types.generated.ts:5678-5718). cmd.run's `then` takes the answer, so setMinted and refresh fit. revokeApiToken and acceptTerms only turn the answer into void, and nobody reads it. postLogout (no command) and postUploadAnswerTerms (base64) do real work and stay.

The first reader's 56/12 leaves out the changed call sites and imports; counted with them it is about 78/22. The net saving, about 56 lines, is larger than the reader's 44.
- **root_fix:** Delete the six command wrappers in lib/api/account.ts, three in lib/api/ingest.ts and the file lib/hooks/useMachineStatus.ts. Callers write commands["set-api-key"]({ provider, secret }) and so on, and useRead(machineStatusRead()). JobsDock.tsx gains the useRead import. Carry the comments that state a fact code cannot show to the call: the secret goes out once; an origin draft reproduces its prompt verbatim.

Re-test: tsc and eslint. Then one press each: save and remove a key, mint and revoke a token, accept the terms, the exhibit switch, open a draft from a dataset and from an origin, build answer terms from a column.
- **deleted:** 78
- **added:** 22
- **visible:** nothing
- **files:** ["lib/api/account.ts", "lib/api/ingest.ts", "lib/hooks/useMachineStatus.ts", "components/account/AccountPreferencesTab.tsx", "components/account/AccountKeysTab.tsx", "components/account/ApiTokens.tsx", "components/account/AccountUsageTab.tsx", "components/onboarding/ConsentGate.tsx", "components/ingest/IngestConversation.tsx", "components/shell/JobsDock.tsx", "lib/hooks/useIngestFlow.ts"]

## S5. Ten named functions only spell commands[kind](payload) a second time, while every other act on the page calls commands directly.
- **verdict:** CONFIRMED
- **why:** lib/api/account.ts:10-31 (six) and lib/api/ingest.ts:13-38 (four) each have one caller, found by grep, and no test names them. Each only renames arguments into the generated payload type, which tsc already checks at commands[kind] (commands.ts:50-68). The two that drop the answer (revokeApiToken, acceptTerms) have callers that read no answer: ApiTokens.tsx:29 passes no 'then', and ConsentGate.tsx:25 passes refresh, which takes no argument. The same files already call commands directly (useIngestFlow.ts:269, :465, :474, :522). postLogout has three callers (Sidebar, AccessGate, AccountProfileTab) and is no command, so it stays.
- **root_fix:** Call commands[kind]({...}) at the ten sites. base64Of moves beside the upload in useIngestFlow, awaited inside the send thunk so a read failure still lands in the command slot. postLogout moves to commands.ts, which already imports door. lib/api/account.ts, lib/api/ingest.ts and their two lines in index.ts go. Keep the comments that say something the code cannot: the secret goes out once, the token text rides one answer, a stale terms version is refused, and an origin draft reproduces its prompt while a dataset draft takes the current config. useIngestFlow shares lines with roots 4 and 6. Re-test: save and remove a key, mint and revoke a token, accept the terms, attach answer terms from a file and from a column, open a draft from a dataset and from an origin.
- **deleted:** 86
- **added:** 42
- **visible:** nothing
- **files:** ["lib/api/account.ts", "lib/api/ingest.ts", "lib/api/index.ts", "lib/api/commands.ts", "lib/hooks/useIngestFlow.ts", "components/account/AccountPreferencesTab.tsx", "components/account/AccountKeysTab.tsx", "components/account/ApiTokens.tsx", "components/onboarding/ConsentGate.tsx"]

## A1. The chat thread is still built as a generic widget for several hosts, and it has one host.
- **verdict:** PARTLY
- **why:** The half that falls: the generic seam is a written design, which the first reader did not name. components/chat/README.md ('the reusable chat core + the delete-list') says another team can keep the core. It says the `run` payload is generic, a `block` is a region a host mounts, and Thread and Composer do not know 'what a `block` or a `run` holds: the host hands `Thread` a `renderRun`'. RunItem<R>, ThreadItem, BlockItem, renderRun and the head/tail blocks are that seam. Dropping them retires a stated product intention, so only the operator can decide it. Dropping it also carries a trap: Thread.tsx:104-106 follows the tail on `[items]`, a new array at every ChatPane render, so stable stored items plus children would stop the follow when a block lands or grows.

The half that holds:
- The store. chat-thread.ts:58-127 is a context, a Threads interface, five useCallback writers and a useMemo around one keyed record. createModuleStore does that job for view-state, workspace and snippet-drag. Sign-out loads a new page (Sidebar.tsx, AccountProfileTab.tsx:143, AccessGate.tsx:18), so a module store leaks nothing the provider did not already keep.
- The AppShell/AppShellInner split. AppShellInner reads no ingest or thread context, so the provider can simply wrap the shell's div.
- The CSS. .chat-pane is the only host of .chat-grid, .chat-panel and .chat-messages (grep), so chat.css:4-6 always beat 9-11. The phone rules (responsive.css:33-35) set padding, gap and grid columns/rows, never flex or overflow, and responsive.css loads last, so they keep winning. chat.css:58 and the max-width/width/align-self part of 132 repeat .chat-msg.ai (line 16) on elements that all carry `ai`.
- **root_fix:** lib/state/chat-thread.ts: one createModuleStore book, `useThread(key)` for ChatPane, and module functions append, setFileDetail, appendRun, clear, move plus a plain getter for the flow's `threads.of` (useIngestFlow.ts:430). ThreadProvider, the Threads interface and the context go. The run payload stays generic. components/shell/AppShell.tsx: one component, with IngestFlowProvider around its div. chat.css: fold lines 4-6 and 8 into the base rules, drop 58, trim 132. Correct components/chat/README.md, which names ThreadProvider, useThreads and the AppShell mount.

Re-test: useLaunch.test.ts mounts ThreadProvider. ChatPane.tsx:50 calls appendRun during render, so check that an ended run files exactly one item and that no render loop or new React warning appears. Check the chat on a phone and on a desktop, a retold reopened draft, and a fresh check-in that starts empty.

Only if the operator retires the README's 'keep the core' intention do R, BlockItem and renderRun go too, with the tail follow kept running at every ChatPane render.
- **deleted:** 100
- **added:** 50
- **visible:** nothing
- **files:** ["lib/state/chat-thread.ts", "components/chat/ChatPane.tsx", "components/shell/AppShell.tsx", "lib/hooks/useIngestFlow.ts", "app/styles/domains/chat.css", "components/chat/README.md"]

## S4. Three stores are written by hand (listeners, version counter, context with its own callbacks) beside createModuleStore, which is the page's one store.
- **verdict:** PARTLY
- **why:** The store half holds for all three. chat-thread.ts:71-127 is a provider with six useCallbacks and a useMemo; AppShell mounts it once per page and never unmounts it, and sign-out is a full page load, so a module store lives as long. theme.ts:50-70 serves one reader (AccountPreferencesTab.tsx:90), and subscribeTheme has no outside user. diagnostics.ts repeats a cache, a listener set and a subscribe for AccountAboutTab.tsx:20. module-store.ts imports only react, so there is no import cycle. Dropping the payload type R does NOT hold as a silent cleanup: components/chat/README.md documents the thread model as a reusable core that is 'generic in its payload' and 'imports nothing from an optimizer module', and HierarchyCycle inside chat-thread.ts or Thread.tsx breaks that. The README also names ThreadProvider and useThreads, which the reader's file list missed.
- **root_fix:** Threads: a createModuleStore book with module functions append, setFileDetail, appendRun, clear and move, plus useThread<R>(key). Items stay stored as unknown, and Thread.tsx keeps its R. Theme: {theme} loaded once from the same storage key; applyTheme sets it and useTheme reads it. Diagnostics: {ring}, loaded by the present read(). In ChatPane, appendRun moves out of render into a layout effect that keeps the previous live cycle in a ref with no cleanup, so an ending seen after the pane was hidden under <Activity> is still filed and no frame lacks it. useIngestFlow shares lines with roots 5 and 6. Update the two README passages, drop the wrapper in lib/hooks/__tests__/useLaunch.test.ts and re-run it. Re-test: a run ending while Chat is hidden, a fresh check-in's thread moving under its draft id, the theme from both controls, a reload in dark.
- **deleted:** 140
- **added:** 75
- **visible:** Nothing in one tab. With two tabs open: today the toggle and the switch re-read localStorage, so after another tab changed the theme the first press here can do nothing and the switch can show the other tab's theme. After, both follow what this tab shows.
- **files:** ["lib/state/chat-thread.ts", "lib/theme.ts", "lib/diagnostics.ts", "components/shell/AppShell.tsx", "components/chat/ChatPane.tsx", "components/chat/README.md", "lib/hooks/useIngestFlow.ts", "components/account/AccountPreferencesTab.tsx", "components/shell/sidebar/Sidebar.tsx"]

## A2. The one check-in flow is an app-wide context, yet its navigation comes in as four callbacks and its acts go down again as props.
- **verdict:** PARTLY
- **why:** Both main halves hold:
- ingest-flow.tsx:33-44 passes four closures over the module function navigate, and useIngestFlow.ts:120-134 declares them. lib/CLAUDE.md says a surface reads the address itself, 'never a callback handed down'.
- Below the provider, useIngest() is read in useIngestItems and handed on as `flow` (IngestConversation.tsx:101-104, 125, 128, 190, 195), then unpacked into DatasetPickList, OptimizerSetupSection, PipelineSetupSection, PipelineDependencies, OriginCheckinPanel and QuestionAnswer. grep shows each of these has one host, the check-in form. NodePane.tsx:69 and CampaignMenu.tsx:37 already read the context directly.

The third half does not hold: 'use the address's own null for a fresh check-in'. The subject has three states: a draft id, a fresh check-in, and null while a run is viewed (ingest-flow.tsx:11-21). 'Nothing viewed at all' is also a fresh check-in, though the address holds none. Null is taken. An object subject would break the `subject !== prevSubject` comparison (useIngestFlow.ts:161) and useCommand's string scope (line 145). NEW_CHECKIN stays.
- **root_fix:** lib/hooks/useIngestFlow.ts: the signature becomes useIngestFlow(subject). It calls navigate itself. The subjectRef and its effect move in, declared before the other effects, so onDraft and onDiscarded still test the subject on screen now. Keep `subject` as the argument: useCheckinSubject lives in ingest-flow.tsx, which imports the hook, so importing it back makes a cycle. ingest-flow.tsx keeps the context and useCheckinSubject. EntryList, SetupBlocks, ReadyBlock, CollisionCard, DatasetPickList, PipelineDependencies, OptimizerSetupSection, PipelineSetupSection and QuestionAnswer call useIngest(). OriginCheckinPanel only drops onApply. CollisionCard keeps its two narrowed slugs. NodeKnobsPanel and NodeSurface keep onApply.

Re-test: useLaunch.test.ts passes the four callbacks. By hand: drop a file while a run is viewed; move to a run while an upload flies (the view must stay on the run); discard the viewed draft and another one; press Start until it moves onto the campaign.
- **deleted:** 90
- **added:** 44
- **visible:** nothing
- **files:** ["lib/state/ingest-flow.tsx", "lib/hooks/useIngestFlow.ts", "components/ingest/IngestConversation.tsx", "components/ingest/DatasetPickList.tsx", "components/ingest/OptimizerSetupSection.tsx", "components/ingest/PipelineSetupSection.tsx", "components/ingest/PipelineDependencies.tsx", "components/ingest/OriginCheckinPanel.tsx", "components/ingest/QuestionAnswer.tsx"]

## S6. The check-in flow copies the draft its own read already holds, and is handed the address and four callbacks that are all navigate.
- **verdict:** PARTLY
- **why:** The callback half holds. ingest-flow.tsx:26-46 passes onMint, onDraft, onDiscarded and onCompose; each is a call to the module function navigate, two behind a check on a ref of the subject. The hook has one mount. The renaming half holds too: review() (useIngestFlow.ts:69-75) renames the served resolution's three fields, and IngestConversation.tsx:257 only unpacks them. Dropping the draft copy is not invisible, and its edge is wider than stated. read-cache.ts::fail empties the entry on the FIRST 404, before the confirm limit, so shownData turns null at once. A draft started from another tab or device 404s as well as a deleted one. In both cases phase stays 'ready' with no draft, ReadyBlock returns null, the operator's half-typed card is gone and useCheckinDraft drops to null under NodePane. Today the card stays. landedServed also carries a followed Start's stage (:225-227), which the reader's after-shape does not mention.
- **root_fix:** useIngestFlow(subject) takes the subject alone and calls navigate itself. It keeps the latest-subject ref for the two on-screen checks (a fresh check-in follows its draft only while still on screen; a discard moves on only if that draft is viewed). The provider becomes value={useIngestFlow(useCheckinSubject())}; passing the subject in avoids an import cycle, since ingest-flow.tsx imports the hook. The ready phase holds the served resolution whole, as a snapshot, in place of three renamed fields; ReadyBlock reads it. phase.draft, commitDraftUpdate and landedServed stay. Shares useIngestFlow with roots 4 and 5. Re-run lib/hooks/__tests__/useLaunch.test.ts with its subject passed as one argument. Re-test: upload while a run is viewed, drop a file onto a run, discard the viewed draft and another one, Start and land on the campaign.
- **deleted:** 42
- **added:** 18
- **visible:** Nothing for the half counted here. Dropping the draft copy as well (about 20 lines more) is only a proposal: a draft deleted, or started from another tab or device, while its review card is open would lose the card at the first failed read; today the card stays.
- **files:** ["lib/hooks/useIngestFlow.ts", "lib/state/ingest-flow.tsx", "components/ingest/IngestConversation.tsx"]

## A7. The check-in's phase keeps a second copy of the served draft and has to keep re-landing it.
- **verdict:** PARTLY
- **why:** The main half fails on a behaviour change. read-cache.ts:231-233 sets slot.entry = null on a 'gone' answer, the first one already, before the verdict is confirmed. shownData(draftNow) is then null. Today phase.draft keeps the review form on screen beside the read's failure line. Derived from the read, the form would unmount, with the text typed in its fields. That happens when the draft is discarded or started from another tab, or on one passing 404. The proposal also makes every `phase.stage === "ready"` guard check a possibly null draft, which gives back most of the saved lines. Its claim about Start is right: retireRead keeps the body.

Two small parts hold:
- The checkin stage's `model` is always the constant 'the check-in model' (useIngestFlow.ts:41, 267; IngestConversation.tsx:44, 52, 123).
- review() (69-75) splits the served OriginResolution into resolution, raised and degradedCause, which ReadyBlock alone unpacks (IngestConversation.tsx:257, 279, 281, 292-293).

This half is below the bar of a root: do it only while these files are open for another one. The named file components/ingest/CheckinLoadingWindow.tsx does not exist; the component is IngestConversation.tsx:44.
- **root_fix:** useIngestFlow.ts: `{ stage: "checkin" }` without model, and `{ stage: "ready"; draft; turn: OriginResolution }` with review() handing over res.resolution whole. IngestConversation.tsx: CheckinLoadingWindow prints the constant text, and ReadyBlock reads turn.last_resolution, turn.raised and turn.degraded_cause. phase.draft, commitDraftUpdate and the landing stay.

Re-test: after the first edit, the last turn's questions and proposals stay on screen, and a degraded turn still offers Re-run.
- **deleted:** 17
- **added:** 11
- **visible:** Nothing for the half that holds. The refused half would make the review form disappear when its draft answers 404.
- **files:** ["lib/hooks/useIngestFlow.ts", "components/ingest/IngestConversation.tsx"]

## A4. useRemoteModel renames served dashboard fields into a model object that one component builds and passes down through three.
- **verdict:** PARTLY
- **why:** Holds for the hook and the RemoteModel type. useRemoteModel.ts:67-91 returns a 24-line object whose skipRefusal, caps, overshoot, overshot, lookahead, heldCall, providerHeld and skipping are plain dashboard fields, four of them under another name. RemoteControl.tsx:18 is the only caller, and the object goes to RemotePanel, SamplesInFlight and LookaheadControls as a source prop. lib/CLAUDE.md and components/CLAUDE.md ask for identity props.

Does not hold for RunLimitsControl. It seeds useState(() => draftsOf(caps)) at mount and re-keys its drafts on capsKey(caps) (RunLimitsControl.tsx:44-58). Reading a dashboard that may be null there needs a second component or an empty-list default before its hooks, on the form that sends budget caps. Its three props are the simpler shape.

The saving is smaller than claimed. The arm functions, the beforeMax effect, the inner/outer hops, the null guard and most imports do not go away, they move, and three parts gain their own reads.
- **root_fix:** Delete useRemoteModel.ts. RemoteControl reads useViewed, useViewedDashboard and useCommand, keeps the beforeMaxSpeed effect (it runs while the panel is closed), the null guard and the skip press, and passes only `cmd` to RemotePanel. RemotePanel reads the entry for `babysat` and the dashboard, and hands RunLimitsControl its three props as today. SamplesInFlight reads the dashboard and useFiles itself. arm, armCells, armAbreast and toggleMaxSpeed move into LookaheadControls beside their buttons.

Re-test: a skip in flight locks the look-ahead and its failure prints on the pill; Max speed off returns to the last look-ahead, also when Max was set while the panel was closed; an L4 inner run's outer and inner buttons; a reader who may not file set-sample-lookahead.
- **deleted:** 122
- **added:** 92
- **visible:** nothing
- **files:** ["components/shell/remote/useRemoteModel.ts", "components/shell/remote/RemoteControl.tsx", "components/shell/remote/RemotePanel.tsx", "components/shell/remote/SamplesInFlight.tsx"]

## S2. Six hooks stand between a read's descriptor (or useAuth) and its reader and only forward it, some with a field nobody reads.
- **verdict:** CONFIRMED
- **why:** All six opened. useActivePointer (useRegistry.ts:80-90): its three callers read only .read, and 'active' has no reader. useMachineStatus.ts is one line over useRead, with three callers. useCampaignPipeline (useConnector.ts:29-34) is called only at :44. useAuthGate (auth.tsx:131-144) has one caller, useCommand.ts:37, which never takes 'authed'. useSearchpointRead has one caller, NodePane.tsx:86, which reads only .cfg and .read. useVerify has one caller, VerifyAction.tsx:55, which looks up one key in each Map. No test or doc names any of them. useRead(couponRead()) and useRead(healthRead()) are already the norm. Two behaviours must be carried over. useVerify's Maps are last-wins over arms whose verify is set, so a plain find would take the first. NodePane's cfg must stay memoized, since useRound's cfg() mints a new object on each call.
- **root_fix:** Callers use useRead(activeRead()) and useRead(machineStatusRead()). useConnector calls useRead(campaignPipelineRead(...)) in place. useCommand takes refresh from useAuth and calls it when failureKind(e) === 'auth'. NodePane calls hooks/useRound at useViewed().address with a useMemo'd cfg and hands TargetProgram cfg and read; the comment on why the address comes from the workspace moves along. VerifyAction reads useDashboard(address) and takes the LAST arm match whose verify is set, in rounds and in line. Shares VerifyAction with root 7. Re-test: a 401 on a command re-probes the session, verify shows its running and filed passes, the node pane holds an edit while the feed moves.
- **deleted:** 118
- **added:** 40
- **visible:** nothing
- **files:** ["lib/hooks/useRegistry.ts", "lib/hooks/useMachineStatus.ts", "lib/hooks/useSearchpointRead.ts", "lib/hooks/useVerify.ts", "lib/hooks/useConnector.ts", "lib/hooks/useCommand.ts", "lib/state/auth.tsx", "components/shell/CriticalAlertBanner.tsx", "components/files/FileTree.tsx", "components/stage/Stage.tsx", "components/account/AccountUsageTab.tsx", "components/ingest/IngestConversation.tsx", "components/shell/JobsDock.tsx", "components/node-surface/NodePane.tsx", "components/searchpoint/VerifyAction.tsx"]
