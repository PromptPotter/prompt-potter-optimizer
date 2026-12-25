# un2: one candidate, one round, one node: each is read once and handed on by its address

You are chain **un2**. Read `briefs/un-rules.md` first (`git show origin/brief/wave-5:briefs/<file>`), then `common.md` and `wave-9.md`, then `briefs/un2-findings.md`.

Commits, in this order (the letters are the findings'):
1. **A pane is about one `DocumentAt`** (R4 and S7 are one finding).
2. **A served arm is drawn as it is served** (R1; `useSearchpointRead` of S2 goes with it): the four points under "Keep these or something moves" are part of the finding.
3. **A verification is read off the round it is filed in** (S2's `useVerify`: the last arm match whose `verify` is set, as today).
4. **An editor is told once whether it may be edited** (R7): a write path, so compare what is sent, byte for byte, before and after.
5. **A model's facts are read where its row is drawn** (R8).
The rest of S2 (`useActivePointer`, `useMachineStatus`, `useCampaignPipeline`, `useAuthGate`) is `un1`'s.
