# x27-deps report

- **Commit:** `a54a9e805` on `f5d69a248` (v0.9.1; origin/main dated Thu Dec 3 16:18:56 2026), branch `arc/x27-deps`. Changes only `webapp/package.json` and `package-lock.json`; touches no `promptpotter/` lines.
- **minimatch route:** first choice. Dependabot #88 also bumps typescript-eslint 8.72.1→8.74.0; its typescript-estree asks for minimatch ^11.0.1 and resolves 11.0.10. No `overrides` entry needed.
- **Lock:** npm 12.0.2 install + update `--package-lock-only` leave it byte-identical. 27 optional entries, same as the base. The base lock has no `@emnapi/runtime` entry, so none could be kept.
- **Gate:** `--only lockfile` green. `npm ci --ignore-scripts` in a scratch copy is clean. `gate.py --web` passes all 8 checks, including eslint, tsc, vite-build, vitest and playwright. No Python changed, so the py gate and equals-main were not run.
- **npm audit --omit=optional:** 0 vulnerabilities.
