"""The key a data root lands under and the stamp its last landing left, read below `jobs/`: a landing writes the stamp
(`application/maintenance/landing.py`), and admission reads it against this code's key (`jobs/interlock.py`)."""

import functools
from pathlib import Path

from pydantic import ConfigDict, Field, ValidationError

from promptpotter.config.paths import LANDED_SCHEMA_FILE
from promptpotter.config.settings import RELEASE_PATTERN
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.io import read_json, read_text_optional
from promptpotter.shared.hashing import stable_hash

# The key a data root lands under (`LandedStamp`): derived from the shapes it stores and each
# shipped member's models a manifest shadow holds, each command's payload and kept answer and the report each shipped
# connector holds its rows to and files its roster in (`scripts/build_specs.py::landing_key_table`), so
# a code move that keeps every shape keeps the key, and shipped beside this module, so no entry hashes a schema.
SHIPPED_KEY = Path(__file__).with_name("landing_key.json")


@functools.cache
def landing_key() -> str:
    """This code's key, as its build shipped it."""
    return str(read_json(SHIPPED_KEY)["key"])


class LandedAs(FrozenModel):
    """Lax on purpose (``extra="ignore"``): the version and the key alone, read off the raw stamp, never
    `LandedStamp`, whose shape an older or a newer release may have moved."""

    model_config = ConfigDict(frozen=True, extra="ignore")
    version: str = Field(pattern=RELEASE_PATTERN)
    key: str | None = None


def landed_stamp(jobs_dir: Path) -> Path:
    return jobs_dir / LANDED_SCHEMA_FILE


def landing_of(jobs_dir: Path) -> str:
    """The landing a root stands under: its last landing's stamp as filed, hashed whole (a root never landed hashes
    none). Every landing writes the stamp anew, so it moves wherever a landing may have rewritten a ledger."""
    return stable_hash(read_text_optional(landed_stamp(jobs_dir)), length=12)


def landed_as_stamped(jobs_dir: Path) -> LandedAs | None:
    """``None`` where the root never landed, or under a stamp naming no ordered version."""
    try:
        return LandedAs.model_validate_json(read_text_optional(landed_stamp(jobs_dir)))
    except ValidationError:
        return None
