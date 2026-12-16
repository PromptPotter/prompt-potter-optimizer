# Security

**Report a vulnerability privately** through GitHub: the repository's *Security* tab → *Report a vulnerability*. Private vulnerability reporting is switched on, so the report reaches the maintainer and nobody else. Please do not open a public issue for it.

**In scope:** the optimizer, its REST API and webapp, and the deployment under `deploy-linux/`. What matters most is anything that lets one account read another's data or spend past its ceiling, bypass sign-in, or run code on the host.

**Supported:** the latest release on PyPI and `main`.

**What to expect:** an acknowledgement within a week, and a fix or a stated decision before any public disclosure. The access model the code is held to is [`docs/operations/access-model.md`](docs/operations/access-model.md).

## Get security notices by email

Subscribe with the form at the foot of every page on [promptpotter.com](https://promptpotter.com). The list is
double opt-in, and security notices go to every subscriber:
- **Before a security release:** a short heads-up with the day and the hour, and no details, so you can be ready to
  upgrade.
- **When it is out:** what was affected, the fixed version and the advisory.

GitHub can tell you when a release or an advisory is published, but nothing before that. The email carries the
heads-up.

## How a fix ships

A public fix shows attackers where to look. So installs hear first, the fix is out before anyone reads about it, and
taking it is one small upgrade.

- **A flaw in PromptPotter's own code** is fixed inside a private security advisory, in its temporary private fork,
  with neutral commit messages. Subscribers get the heads-up first. The patch release, the hosted instance's update
  and the published advisory then go out in one sitting, which keeps the time the fix is public before it is
  explained short.
- **A vulnerable dependency that ships** (in the wheel, or on the hosted instance) already has a public advisory, so
  the race is how quickly installs upgrade. Its fix lands directly after the last release commit and ships as a patch
  release that holds the fix alone, never waiting on unreleased work. A development-only one (a test or build tool)
  rides the next ordinary release.
- **An affected release is yanked on PyPI**, with the fixed version named as the reason, so `pip` no longer picks it
  and warns anyone who pins it. Accounts on the hosted instance get a notice in the app.
- **Before every release,** `python scripts/gate.py --release` runs pip-audit on the Python lock, the npm advisories on
  the webapp's lock, and the open Dependabot alerts.

## Staying patched when you run it yourself

How you set this up is yours, and an assistant can set it up from this page. What matters:

- **Hear about fixes:** the email list above, plus watching this repository's releases and security advisories, or
  Dependabot alerts in your fork.
- **The built-in check:** once a day the app sends one GET to pypi.org naming its version, nothing else. A release
  we yanked for security, or one with an advisory, shows a banner to the host, and a line on `new` and `resume`.
  `RELEASE_CHECK=false` in the app's `.env` turns it off.
- **Upgrade soon:** a patch release changes only the fix, so taking it is safe. A box moves to a release with
  `$INSTALL_DIR/current/deploy-linux/update.sh <tag>`, as [`deploy-linux/README.md`](deploy-linux/README.md) shows.
- **Audit what you run:** pip-audit and the npm advisory check run on any clone, on a schedule if you like. The
  Dependabot check reads the alerts of a repository you maintain, such as your fork.
