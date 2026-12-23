# h2d: the install, and the page a host draws (h2's link 4)

You are chain **h2d**. Read whole, each with `git show origin/brief/wave-5:briefs/<file>`: `common.md`, `RUNNER.md`, `wave-6.md` and
the brief `h2-a-host-draws-the-webapps-own-views-over-one-door.md`; then two reports, h2's and h2c's
(`git show origin/out/<id>-report:report.md`). This stub wins over all, then the brief, then `wave-6.md`.

- **Model: Opus. BASE: `20811103d`** (`origin/arc/h2c`: links 1 to 3, proven). Start with `git checkout -B arc/h2d 20811103d`.
- **The install is given** (the operator, 12-23): `@modelcontextprotocol/ext-apps`, `^2.2.0`, into `webapp/`'s dependencies, on this branch, by npm **12.0.2** on
  Linux. It lifts the brief's house rule 2 for this one package and what it requires. Do it first, alone, as its own commit:
  1. `npm --version`. If it is not 12.0.2, run that one version for the lock alone: `npx -y npm@12.0.2 install --package-lock-only @modelcontextprotocol/ext-apps@^2.2.0`
     in `webapp/`. Never upgrade the machine's own npm, never `npm update`, never `--force` or `--legacy-peer-deps`.
  2. Print the lock's diff as a list: each package added, removed or moved, with its version and licence. **Stop** if a package that stands today changes its
     version, if a licence is not MIT, Apache-2.0, ISC or BSD, or if an install script (`hasInstallScript`) comes in.
  3. `npm ci`, `npm audit --omit=dev`, `gate.py --web`: green before you write a line of the page. Commit `package.json` and `package-lock.json` alone.
- **Then link 4 as the brief writes it.** Its last two guards print as the table says, or stop.
- **What h2c decided, and you build on:** `show-run` and `read` are offered where the page is built and the client declares the extension; the views are leader,
  candidates, spend, heatmap, samples, optimizer, leader and candidates by default; the display modes sit on the resource.
- **It adds a build output:** check that the deploy's build and the wheel carry `boxes/index.html` as they carry the other pages, by reading their lists; name the line, and
  change it only where a list names pages one by one.
- **You reach no real host and take no screenshot:** the brief's § Lander's checks holds both. Do not claim the page draws. Drive it instead in the
  repo's own test DOM or a headless script you never commit: the tool's result mounts the named views; a refusal mounts its sentence; the beat asks only
  what is mounted and stops when hidden.
- **Red allowed at base and tip:** `test_a_waiting_send_names_holds_that_were_open`. Every leg UNMOVED against `20811103d`, `--digests` equal. Set each `BASELINE` row you
  move to its measured value, its reason in the commit body.
- **Report** on `out/h2d-report`: the lock's list, the page's size, the build's file list beside base's, the CHANGELOG line, and the checks owed by eye in the order a
  person should do them.
- **Push:** `wip/h2d` after every commit, then `arc/h2d`, `out/h2d-report`. Push nothing else. No paid call, no xdist, no WSL gate, never `--no-verify`.
