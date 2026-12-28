# rt-guard: the shell guard keeps edits visible, and nothing else

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `.claude/hooks/shell_file_io.py`, `.claude/settings.json`, `scripts/gatehouse/` where the `instruction-files` check runs its `--selftest`.

**The operator's decision (28 December):** "drop the refusal of reading, keep the refusal of editing, and cover the working folders too": yes. The hook exists because he wants to SEE edits: an edit made with the Edit or Write tool shows as a change, one made through the shell does not. In a week it refused some 750 of 62,489 commands: 475 for reading, 250 for a Python script on standard input, 16 for editing or writing. And it guards only the folder a session was opened in, while most work happens in worktrees beside it.

**After.**
1. The rules `edit` and `author` stay, for Bash and PowerShell. `read`, `read-once` and `py-stdin` go, with all that only they need: pagers' operands, the runtime folders, the record rule, their samples. `sed -i` and its like are edits and stay refused.
2. The guard covers every working folder of the repository: the main checkout and each worktree, wherever the session was opened. Find them by reading git's own files (`.git/worktrees/*/gitdir`, a worktree's `.git` file and `commondir`), no child process: the hook runs before every command and must not get slower. Files outside any of them (a scratch folder, another repository) are none of its business; nor is what `.gitignore` names, if that can be told cheaply, else say so.
3. PowerShell's own reader is about 225 lines and has refused once. Find the smallest form that still sees `Set-Content`, `Add-Content`, `Out-File`, `Tee-Object`, `New-Item -Value`, `>` and `>>` writing literal text, or editing a file read in the same line, in a working folder. Missing a strange spelling is fine; refusing a harmless command is not.
4. `--selftest` proves the kept rules with a handful of samples, a worktree beside the main checkout among them. Every sentence elsewhere that tells an agent the shell may not read goes too (`CLAUDE.md` files, skills, docs).

**Measure:** the hook's time per command before and after, ten runs in turn. Lines before and after: it should lose at least half.
**If your session may not edit `.claude/`,** do not work around it: put the new file under `proposed/` on the arc branch and say so; the operator's side moves it.
**Rules.** No line in `CHANGELOG.md`. Nothing else changes. The repository is public.
**Report:** at most 40 lines.
