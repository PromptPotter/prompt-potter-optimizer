"""One row per model, read through `model_row`: what we MEASURED (`profile`), what the model is
CLAIMED to accept where no fetched card says (`accepts`), and a `rate` where no fetched list prices
it. The shipped rows lie under the host's `<data root>/model_catalogue.yaml`, per model and per
section, so a model arrives, or a measured row moves, with no release."""

from pathlib import Path

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.io import read_yaml_optional
from promptpotter.infrastructure.store.read_model import Signature, derived, file_sig
from promptpotter.shared.errors import FileKind, FileUnreadableError, validation_reason

CATALOGUE_FILE = "model_catalogue.yaml"
SHIPPED_CATALOGUE = PACKAGE_ROOT / "assets" / CATALOGUE_FILE


class Profile(FrozenModel):
    """Measured, so it only narrows. A profile IS the claim that this model reasons: an
    unprofiled model is never assumed to."""

    # Below this a reasoning model spends its whole output budget thinking and emits nothing.
    min_max_tokens: int = 0
    refuses_efforts: frozenset[str] = frozenset()
    # Never subtracted, only reported. `None` is unprobed; `frozenset()` is probed, all distinct.
    indistinct_efforts: frozenset[str] | None = None
    # The hosts a gateway tries for a node naming none: hosts of one model disagree systematically.
    default_route: tuple[str, ...] = ()


class Accepts(FrozenModel):
    """Claimed, laid over the fetched card field by field; `None` leaves the card's answer."""

    reasoning_efforts: list[str] | None = None
    context_length: int | None = None


class RowRate(FrozenModel):
    input_usd_per_mtok: float
    output_usd_per_mtok: float


class CatalogueRow(FrozenModel):
    profile: Profile | None = None
    accepts: Accepts = Accepts()
    # Per provider, read by `pricing.py` alone, over the floor and the fetched list.
    rate: dict[str, RowRate] = Field(default_factory=dict)
    note: str = ""


class CatalogueFile(FrozenModel):
    models: dict[str, CatalogueRow] = Field(default_factory=dict)


CATALOGUE_SHAPE = TypeAdapter(CatalogueFile)


def host_catalogue(home: Path) -> Path:
    return home / CATALOGUE_FILE


def catalogue_sig(home: Path) -> tuple[Signature | None, Signature | None]:
    """What every table derived from the catalogue is kept by: a host edit re-reads it."""
    return file_sig(SHIPPED_CATALOGUE), file_sig(host_catalogue(home))


def _rows(path: Path) -> dict[str, CatalogueRow]:
    """Authored, so a row that does not load refuses, naming the file and its key."""
    try:
        read = CATALOGUE_SHAPE.validate_python(read_yaml_optional(path) or {})
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.STORED_CONFIG, path=str(path), reason=validation_reason(exc, shown=3)
        ) from exc
    return {normalize_model_id(model): row for model, row in read.models.items()}


def _laid(home: Path) -> dict[str, CatalogueRow]:
    """Per model and per section: a host section replaces the shipped one whole."""
    shipped, host = _rows(SHIPPED_CATALOGUE), _rows(host_catalogue(home))
    return shipped | {
        model: CatalogueRow.model_validate(
            {**shipped.get(model, row).model_dump(exclude_unset=True), **row.model_dump(exclude_unset=True)}
        )
        for model, row in host.items()
    }


def catalogue(home: Path) -> dict[str, CatalogueRow]:
    """Keyed by the normalized ``org/model`` id, as laid under `home`'s host file."""
    return derived(("model catalogue", host_catalogue(home)), sig=catalogue_sig(home), compute=lambda: _laid(home))


def model_row(home: Path, model: str) -> CatalogueRow | None:
    return catalogue(home).get(normalize_model_id(model))
