import enum


class MeasurementRole(enum.StrEnum):
    """Why a scoring pass ran, stamped on every answer it files: provenance an id cannot carry."""

    ORIGIN = "origin"
    PANEL = "panel"
    ADOPTED = "adopted"
    PROPOSER = "proposer"  # A proposer's read of the individual it mutates (GEPA's minibatch parent).
    # The origin panel beside a draw: the round's election pools it, no cross-round read does.
    OVERLAP = "overlap"
    TARGETS = "targets"  # The rows a surviving edit was written for, beyond its round's draw.
    VERIFY = "verify"
    BENCH = "bench"
    NOISE_FLOOR = "noise_floor"

    @property
    def is_proposal(self) -> bool:
        """An arm its round proposed: never a reference it read beside them, the adopted or a proposer's parent."""
        return self not in (MeasurementRole.ADOPTED, MeasurementRole.PROPOSER)


class RoleScope(enum.StrEnum):
    """Which roles a reading of an individual's cells may see; two scopes never pair."""

    DECISION = "decision"
    REPORT = "report"
    BENCH = "bench"
