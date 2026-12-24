# rv1: the money and the starts of the joined tree (partial, being worked on)

Base `276af8c`, tip `wip/ln27` = `39c8f0c` (`arc/ln27` did not exist at the start).

## 1. An account on the default allowance cannot start a comparison of two roots under a dollar cap: serious, new since the base
With nothing running, preview and start both answer
`host_allowance_exhausted | $0.00 / 0 tokens drawn of $0.300 / 5,000,000 tokens; $0.0600 / inf tokens held by your running campaigns`.
ROOT `promptpotter/domain/money_admit.py::AccountWallet.past`: an axis `_reserve` leaves unnamed holds nothing; `.as_amount` reads it as infinite.

## 2. A budget stop prints a command that does not run: minor, new since the base
`cli: resume --max-usd` exits 2, `argument --max-usd: expected one argument`.
ROOT `promptpotter/domain/phases.py::STOP_REASON_INFO`, SPEND_BUDGET and TOKEN_BUDGET.
