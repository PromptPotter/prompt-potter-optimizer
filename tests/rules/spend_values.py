"""Values the money rules and edges share: a remote backend's cells, and an account's opening."""

from promptpotter.domain.money_admit import BackendCells

# A remote backend's cells, which go out on the box's keys.
_CELLS = (BackendCells("termnorm", "host", priced=True),)


# A grant set on an account opened before any charge: its coupon draws on the whole bill.
_OPENED = "2000-01-01T00:00:00Z"
