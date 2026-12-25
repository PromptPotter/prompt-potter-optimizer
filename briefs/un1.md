# un1: what a person does on the page is called directly

You are chain **un1**. Read `briefs/un-rules.md` first (`git show origin/brief/wave-5:briefs/<file>`), then `common.md` and `wave-9.md`, then `briefs/un1-findings.md`.

Commits, in this order (the letters are the findings'):
1. **Every act calls its command** (A3 and S5 are one finding): the ten forwarding functions go, `lib/api/account.ts` and `lib/api/ingest.ts` with them; `useMachineStatus` goes.
2. **The reads and the session are read where they are used** (S2): `useActivePointer` (its readers but `FileTree.tsx`), `useCampaignPipeline`, `useAuthGate`. `useSearchpointRead` and `useVerify` are `un2`'s. If `FileTree.tsx` is the
   last reader of `useActivePointer`, leave the hook and say so.
3. **The thread, the theme and the incident list are stores like every other** (A1 and S4): `components/chat/README.md` keeps its rule that the thread is generic in its payload.
4. **The check-in flow reads the address itself and its parts read the flow** (A2, S6, A7's two small parts).
5. **The remote control reads what it draws** (A4), only as far as the second reader says it holds.
