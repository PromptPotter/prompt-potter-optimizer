# pw1: potter's wire says one thing once (R27, first two rows)

Base `afd737e9d` · `arc/pw1` · `origin/main` dated Fri Dec 18 12:00:05 2026 +0100. No paid call, no holdout file edited.

| link | commit | package + / − | test code + / − |
|---|---|---|---|
| 1 a fork or a stop is a whole reply | `3996982` | 112 / 65 | 6 / 6 |
| 2 the critique files its fix axis | `ed4f28ef3` | 25 / 24 | 6 / 5 |

(hand-written files) `package_lines` 110965 → 111012 · `test_lines` 16911 → 16912 · `test_facts` 231 → 231. LEAN: no, +47; the arms, the whole-reply rule and the envelope's path rule.

**Schema as sent** (L2, fork offered): `{"type":"object","required":["reply"],"additionalProperties":false,"properties":{"reply":{"anyOf":[{"$ref":"#/$defs/L2ContextOutput"},{"$ref":"#/$defs/fork_proposal"}]}}}`. The root stays an object; each arm is a closed object, every key required. The one union form is `anyOf`, which `wire_closed` already emits for every nullable field. Size 3802 → 4144 characters: the second arm. No control offered: unchanged (2600).

**Lander must probe:** on Together, send L2 with a fork offered under this schema about 120 times; count replies ending at `max_tokens` in whitespace (was 10 to 12 of 120).

**Re-tests.** Row 1, whether a fork alone parses: before, the wire required `fork_proposal` and four steer keys; after, `{"reply":{"fork_proposal":…}}` parses, lands no steer, and a flat or unoffered reply is refused. Row 2, `git grep priority_fix`: two readers split on a colon → 0.

**Gate at tip:** 31 checks green (`--py --web`); link 1 alone, 25 green (`--py`). `equals-main` is red by design:
- 0 decisions moved in any capo, capo-pobb, gepa or levi leg. `controlled` and `arms-unread` list capo and gepa arms as moved: only the potter critique request in their shared directory.
- potter legs: requests, plus rounds and served files holding `fix_axis`. `healed`, `healed-cut`: also the repair's error text and length.
- L4 legs: the outer edits potter's critique prompt, whose text moved, so arm ids and bootstrap draws moved (`p_best` 0.325 → 0.333). In `nested`, no outer arm, stop or pick moved. I read the `nested` trace; the other L4 legs I attribute from the same moved parts.

**Keys:** `treatment:potter` 8f8ea837 → e51c1584; `estimator` a4250ce5 → c5863d6f, its 21 inner cells the same set in another order. **Wipe:** landing key moved (cycle, draft and workspace ledgers; record, reply, state): run data needs `land-data --reset`.

**Decided in-run**
- L3 and `terminate_proposal` take the same fix: `_controls` is shared. L3 alone keeps the standing plan.
- The parse stays flat fields, so the frozen rebase journey holds unedited.
- A control alone is not judged by L2's steer checks.
- A renamed field lost its checks (`_wire_variant`): a renamed `mechanism` accepted a role tag. Fixed in link 2, one row holds it (admitted loss: trust, prompt fence); a second row holds `fix_axis`.
- `scripts/offline_world.py::_shape` and the scripted critique follow the wire: the fake's reply shape, no scenario.

Shared definitions touched: `llm_calls.py::offered_paths`, `optimizer_state.py::CritiqueReadout`, `escalation.py::TransitionResult`.

## Rows closed
- **A fork is not a whole reply on L2's wire.**
- **The critique's fix axis is parsed twice**

## Rows to file
- **No leg sends a proposal alone.** The offline world's script writes a steer and a fork in one `reply`, which a strict host cannot. I ran the `rebased` leg once with the fake edited to a fork alone (not committed): fork at round 3, decline worded at round 4, same ends, rounds and unlock as the frozen leg, 0 steers landed. L3's proposal alone was probed at its parse only. Root (R29): a leg knob whose L2 answers a fork alone and whose L3 answers a stop alone, asserting the standing plan and steer are kept. A holdout change, so its own chain. Keys: B.

## Symptoms
- `scripts/offline_run.py::inner_half`: the estimator's key moves when only the order of its inner cells moves. Suspected root: the corpus is filed in arm-id order, not by content.
- `domain/optimizer_template.py::_unsaid`: a fork proposal with every field null is dropped as unsaid, with no line filed. Older than this chain.
- `docs/specs/roadmap.md` line 379 still tells of L2's runaways; not edited, by rule.
