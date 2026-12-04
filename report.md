# x27-notice report

**Base** `a488437e0` (ancestor of `origin/release/next`); `origin/main` last commit Thu Dec 3 16:18:56 2026 +0100.
**Arc** `arc/x27-notice` = one link, `e1239a057` feat(release): an install hears of a security release at every door.
+276/−13 over all files; `promptpotter/` +123/−1 (LEAN: net +122, the fix's own substance: the check, its served
field, four door lines; ledger raised with reasons in the commit body: package_lines, settings_env +1, deferred_imports +1).

**Where each entry point shows it**
- REST: `MeResponse.release` (`/api/v1/auth/me`), served to the host only, `None` for any other account.
- Webapp: `CriticalAlertBanner` pins it (danger) on security; `AccountAboutTab` gives a quiet line under Version for newer/unknown.
- CLI: one stderr line on the welcome, `new`, `resume` (security and newer only).
- `/potter-run`: Style line "Relay a security notice to the operator at once".
- `embedded_run`: first line on the run's `readout_sink` (`run_campaign`, `run_head_to_head`); `answer_read` of `me` carries it too.

**Switch** `RELEASE_CHECK` (bool, default on; off in `tests/conftest.py`, `gate.py`, `offline_run.py`).

**Live read** (0.9.1): `current | v0.9.1 is the latest release`.

**Proof** Two facts in `tests/test_security.py` § 13 (red at base: the module did not exist). Full gate: 31 checks green.
Equals-main: 59 legs `UNMOVED; derived UNMOVED`; digests identical at base and tip (potter `a84f8bd9db28050e`,
capo `326a00b8218a89ce`, gepa `3a9c55265a5f98ed`, levi `4908e021ba6b49bf`, capo-pobb `f0b6efcdb14eb5ba`, estimator `fbf5c7990e9d531a`).
No wipes. Decided in-run: the application layer may not log (`faults`), so embedded's channel is the readout sink.

## Rows to file
- **A release check reads newer as "PyPI's latest differs from this release"**: a prerelease installed above the latest would read newer. `maintenance/landing.py::_release` (int-tuple parse, outside my Owns) is the one version order; a shared release-order rule both read closes it.

## Symptoms
- `wip/x27-notice` holds the pre-squash wip commit; the arc carries the squashed link (no force-push).
- `promptpotter/application/release_notice.py::release_notice`: the first `/me` of a day waits up to 2×3 s on PyPI inside the read; a background refresh would remove it.
