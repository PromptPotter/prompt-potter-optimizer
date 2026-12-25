# fx6: what the reviews found about money, launches and the way up

Base `572ef9c71`, tip `arc/fx6` `1c7a5178a`. Keyless, no paid call. `wip/fx6` stops at an earlier draft of commit 6: read the arc.

| finding | commit | what holds now |
|---|---|---|
| rv1 1 | `52a9c2c56` | an axis nobody named holds nothing on the wallet of the root asked beside it |
| rv1 2 | `fe78bb51e` | a launch with no cycle yet moves its ceiling with its claim, at its LAND, so one division counts both |
| rv2 3, rv1 3 | `d7ebde7c9` | the offer asks the ceiling the admission asks; each stop's act says what goes in its field, checked at import |
| rv1 4 | `fd5d68716` | `max_price` bounds the listed price; a cache-write or reasoning surcharge stays as listed |
| rv2 1, rewind steer, `--max-rounds 0` | `c7245a73f` | `nodes` typed with an optimizer stay, or are refused by name; a rewind refuses a steer; no warning for a round never opened |
| rv3 1–4 | `e6c4a811e` | see below |
| line count | `1c7a5178a` | single-caller helpers and a one-member protocol removed |

**Also fixed, in `d7ebde7c9`:** an account with a metered coupon had its resume refused against its own campaign's history.

**rv3 1, run with the real scripts** (stub `sudo`, `systemctl`, `systemd-run`, `npm`, `uv`; a data root and one refund line written by v0.9.1's code):
- Base: "nothing changed", then the installer it names leaves the app down. Tip: both scripts refuse, v0.9.1 keeps serving.
- The command printed, run as printed: v0.9.2 up. From there `update.sh main --reset` lands without the refund line; with it the tip refuses and v0.9.2 stays up, as Upgrading step 6 says (I did not make that hand edit).
- The tip's installer on an empty box, and again over it: up both times. It also refuses where paid answers would drop (that dry run was stubbed), since the app would not start there.

**Placed elsewhere than expected:** the rewind refusal sits in `launching.py::fork_lay`, not the payload: `offline_run.py` (holdout) previews a rewind with a steer that moves nothing. `test_fork` relied on a steer beside `keep_rounds`; it now forks from the origin.

**Proof.** Full gate `--py --web --against 572ef9c71`: 32 checks, `equals-main` alone red. Every trace unmoved; 11 legs' `readout.log` moved, on purpose. Ten: `resume --max-usd` (or `--max-tokens`) now says which cap to give. `joined-needs-rows`: its two starts of round 0 alone lost the "cap is under one round's walks" warning (commit 5's, so run end to end there). `--digests`: identical. No prompt text moved.
**Landing key** `5056638f62497ff8` → `37e0c75ea2cb16f0`: the cached host price list holds the two surcharges. A cache, refetched; nothing kept is touched.

**Net lines:** `promptpotter/` 0 (`package_lines` 112723 → 112723); tests −1 (`test_lines` 16911 → 16910, `test_facts` 231 → 231); `deploy-linux/` +18; docs +1; webapp 0.

**No new fact.** `test_a_share_is_a_function_of_the_ceiling_and_the_parts` now walks the launch of commit 2 (red before it). Commit 4 has none: no fact holds that rule today, and the ledger row "No leg lays a `max_price`" stands.

**Seen, not changed:** a typed `null` over a named dataset's value is still dropped without a word; keeping it could lift a default dollar cap.
