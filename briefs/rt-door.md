# rt-door: the page's sign-in, account and bulletins, and the shared parts, know no campaign

Base: `8012d7fb54` on `origin/base/roots53`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `briefs/rt-lean-report.md` § Part 2 (The page), `webapp/components/{account,login,onboarding,bulletins,ui,act}/`, `webapp/lib/auth.tsx`, `webapp/lib/api/`. Work on `arc/rt-door`.

**Why.** The operator will take sign-in, account and bulletins to other sites. Today these 21 files (2,096 lines) pull in 173 files (14,700 lines), because shared parts import a campaign's words: `ui/Rows`, `ui/Changed`, `ui/Plot`, `lib/api/errors.ts`, `useFiles.ts` (the lineage), `lib/api/reads.ts` (campaign addresses). That is the wrong way round on its own account: a table or a plot that knows a campaign can be used for nothing else.

**After.**
1. A shared part (`components/ui/`, `lib/api/errors.ts`) names no campaign, run, round or candidate: the campaign's side hands in the word, the unit or the row it wants shown. Where a part has one caller, it is no shared part: move it to that caller.
2. The account's pages, sign-in, onboarding and bulletins import shared parts and their own reads only. The table of reads may stay one file if the import graph shows that costs nothing; if it is the tie, each side states its own reads and the one fetcher serves both.
3. The Usage tab and the keys' "last used" link to campaigns: they stay tied. Say it in one line, do not build a way around it.
4. The rule that keeps it so rides a check that exists (`eslint`'s import rules, if the config has them); no new tool, no new check. If there is none that fits, say so and leave it.

**What it is not.** No component library, no theme change, no context or provider added, no wrapper kept beside what it wraps.

**Nothing looks or behaves differently:** pictures of the account tabs, the sign-in page, a bulletin, the leader pane, a candidate's changes, the heatmap and one plot, base beside tip, desk and phone, light and dark, and every pair compared by pixels.

**Size.** `browser_lines` no larger than the base; the built page's size before and after, whole and for the sign-in page alone.

**Rules.** No line in `CHANGELOG.md`. No new test. Package files are not yours (`rt-account` and `rt-quick` work there); a served type does not change. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-door-report`, at most 45 lines): the graph of the 21 files before and after; each tie and where it went; what stays tied; lines + and −; the pixel table.
