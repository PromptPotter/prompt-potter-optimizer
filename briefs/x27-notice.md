# x27-notice: an install learns when a security release is out, on every entry point

**BASE:** `a488437e0` = release/next: `a3a0c9c7c` (deps and security docs), then x23–x26 landed. `common.md` binds you;
where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

## Why (operator, 12-04)

"In case of security problems we need to contact users so they all get pinged right away … a codebase that has
occasional patches isn't complete without this cookie-cutter feature."

The email list and the release order are already written: `SECURITY.md`, and `potter-release` § A security release.
This chain adds the in-product half, the standard update check that self-hosted tools carry.

## The signal (read from a real response, 12-04)

`https://pypi.org/pypi/promptpotter/<installed>/json` carries `info.yanked`, `info.yanked_reason` and
`vulnerabilities` (a list; `[]` today). `https://pypi.org/pypi/promptpotter/json` carries `info.version`, the latest
release.
- **The release step emits the signal:** the skill yanks every affected release with the reason
  `security: upgrade to X.Y.Z (<advisory id>)`. A yank whose reason starts with `security:` is the notice, so it
  works the minute the yank is made, for both a flaw in our code and a dependency fix.
- `vulnerabilities` arrives later through OSV. Read it too: a non-empty list is also a security notice.
- Check the shape of a vulnerability entry against PyPI's JSON API docs; this brief does not name its fields.

**The answer has three states:**
- **security:** the reason or the advisories, and the version to take;
- **newer:** a later release exists and nothing is wrong with this one;
- **current.**

A failed or switched-off check is **unknown**, with its reason, never "current" (architecture §0: honest traces).

## Shape

- **One rule in `application/`:** the check, its three states plus unknown, and a short timeout.
  - Stdlib HTTP only, no new dependency. One GET per URL, no identifier sent.
  - Kept in memory per process and checked at most once a day.
  - **It persists nothing in the data root and moves no landing key:** x27-migrate owns `data_root.py` and the
    keys, and runs beside you.
- **A switch** in `config/settings.py`: on by default, and off under pytest, the gate and `offline_run.py`. A test
  stubs the fetch, so the suite never touches the network.
- **Entry-point parity:** the notice reaches all five entry points on existing channels.
  - **REST:** it rides the payload the webapp already reads at sign-in (the served `Root`, or what holds the
    version); no new route unless none fits.
  - **Webapp:** a banner the host sees when the state is security, with the version and the upgrade line. A quiet line
    where the version shows for newer and for unknown. Accounts that cannot upgrade the install see nothing: the
    pop-up bulletin reaches them.
  - **CLI:** one line on entry (welcome, `new`, `resume`) for security and newer; nothing for current.
  - **`/potter-run`:** one skill line, "relay a security notice to the operator at once".
  - **`embedded_run`:** the notice on its existing event or log channel.
- **`SECURITY.md` § Staying patched:** one bullet naming the built-in check, what it sends (one GET to pypi.org with
  the version), and the switch. Plus one `CHANGELOG.md` line, in a user's words.

## Owns

- the new `application/` rule and its test;
- the switch in `settings.py`;
- the surfaces above;
- `SECURITY.md`;
- the `/potter-run` skill line.

**Shared:** `CHANGELOG.md`, with x27-migrate; each of you adds its own lines. Never touch `data_root.py`,
`maintenance/`, `CLAUDE.md` or the store docs.

## Proof

- **The fact, red at base:** with PyPI stubbed to a yank whose reason starts with `security:`, every entry point shows
  the notice. A stub that fails shows unknown, never current.
- Equals-main: `offline_run.py --against` BASE's home shows every leg UNMOVED. The switch is off there, so no request
  is sent.
- `gate.py --changed` per link; the full gate once at the tip.
- One live read of the real PyPI response, which gives current or newer for the installed version. Paste the line.

**Push:** `arc/x27-notice`. Your **report** (`out/x27-notice-report`, at most 200 words) covers:
- the links, as +/−;
- where each entry point shows the notice;
- the switch's name;
- the live read;
- the gate's result;
- Rows to file;
- Symptoms.
