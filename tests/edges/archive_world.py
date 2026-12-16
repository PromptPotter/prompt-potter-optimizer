"""What the archive's edge files share: a displaced line."""

from typing import NamedTuple

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.paired_reading import ArmKey


class _Displaced(NamedTuple):
    parent: CycleHop
    fork: CycleHop
    before: list[tuple[int, ArmKey]]
