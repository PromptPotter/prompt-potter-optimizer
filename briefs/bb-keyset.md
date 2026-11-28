# bb-keyset: a member's imports key as the names they bind, then N14's three cut splits (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 rows **N2** and **N14**, and debt area 14's row "A member's behaviour key moves when an import is
re-sorted or split".

**The root.** The settled rule is that a member's key reads the names an import binds, never a module
path. `scripts/offline_run.py::_unvouched` still keys a scope's imports as its statements in order. So
re-pointing a name to a module that sorts elsewhere re-orders the list, and one import split in two adds
an entry: bb-splits measured five keys moving under the `sample.py` → `bank.py` rename alone.

**Two links:**
1. **The key.** A scope's imports key as the sorted set of `(bound name, what it binds)` pairs, never
   statement order. This re-keys every built-in ONCE: regenerate `behaviour_keys.json` and name each
   digest old→new. Prove the rule: re-point `optimizers/capo/members.py`'s `Sample` import to a module
   sorting elsewhere, and split one import in two; neither moves a key.
2. **The three cut splits** (bb-splits cut them for the key):
   - `domain/sample.py` → `domain/bank.py` (sample.py goes);
   - `domain/scoring.py` → `scoring.py` + `scoring_spec.py`;
   - `domain/spend.py` → `spend.py` + `money_text.py` (the served words).

   Re-check each at BASE by symbol; if a file no longer holds two concepts, leave it and say so. These
   must move no key after link 1.

Owns: `scripts/offline_run.py` (`_unvouched`), `assets/behaviour_keys.json`, the three `domain` files
and every import line that names them, and their tests and docs. Running beside you, whose files you
touch by import lines only (name each in the commit body): `bb-stop` (N5), `bb-store` (N6) and
`bb-resolve` (N9).

Done when:
- link 1's two probes move no key, and every built-in's old→new digest is named;
- `git grep -n "domain.sample\b\|domain/sample.py"` is empty;
- equals-main shows decisions and requests unmoved for every leg;
- the full gate is green.
