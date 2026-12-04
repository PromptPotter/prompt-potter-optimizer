# x27-deps: close the two open Dependabot alerts in one commit placed right after v0.9.1

**BASE:** `f5d69a248` = `f5d69a248` (`chore(release): v0.9.1`). Deliberately NOT release/next: this commit goes directly
after the release commit, and release/next's 17+ landings are rebased onto it later. None of them touch
`webapp/package.json` or `webapp/package-lock.json`. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**The two alerts** (both `webapp/package-lock.json`, development scope; neither ships in the wheel or the built app):
- **#176, critical:** `cross-spawn` 7.0.6, `GHSA-ghv9-86vm-4v8m` (command injection on Windows when it spawns batch
  files). Fixed in 7.1.0. Dependabot PR #88 already bumps it to 7.1.2: its commit is `dbf8fb346`.
- **#177, medium:** `minimatch` 10.2.6, nested under `@typescript-eslint/typescript-estree`, `GHSA-c859-jr93-m5j4`.
  Fixed in 11.0.8.

## Steps

1. Cherry-pick `dbf8fb346`.
2. **minimatch:**
   - First choice: a `@typescript-eslint` bump whose `typescript-estree` depends on `minimatch` ≥ 11.0.8.
   - Else an npm `overrides` entry pinning that nested `minimatch` to `^11.0.8`, if `eslint` and `tsc` stay green with
     it.
   - Say which, and why.
3. **Regenerate the lock only with npm 12.0.2 on Linux:**
   - `npx -y npm@12.0.2 install --package-lock-only`, then `npx -y npm@12.0.2 update --package-lock-only <pkgs>`.
   - Other npm versions break it: npm 11 drops hoisted `@emnapi/runtime`; Windows drops the Linux/wasm optional
     platform packages.
   - Check that the lock keeps its top-level `node_modules/@emnapi/runtime` entry and the optional platform entries.
4. **Prove it:**
   - `python scripts/gate.py --only lockfile`;
   - `npm ci --ignore-scripts` in a scratch copy;
   - `python scripts/gate.py --web`, or at least eslint, tsc and the build;
   - `npm audit --omit=optional` names neither advisory.
5. **One commit:** `chore(deps): cross-spawn 7.1.2 and minimatch 11 close Dependabot #176 and #177`. Its body names
   both GHSAs and the minimatch route. Add one CHANGELOG line only if a user would notice; a dev-only bump is not
   one.

**Push:** `arc/x27-deps` (one commit on `f5d69a248`). Never push release/next.

**Report** (`out/x27-deps-report`, at most 120 words):
- the commit;
- the minimatch route;
- the lockfile checks;
- the gate's result;
- the npm audit result.
