"""One row per model, read through `model_row`: what we MEASURED (`profile`), what the model is
CLAIMED to accept where no fetched card says (`accepts`), and a `rate` where no fetched list prices
it; and THE menu, which model is offered at which seat (`registry.py::menu`). The shipped file lies under the host's
`<data root>/model_catalogue.yaml`, key by key, so a model arrives, or a measured row moves, with no release."""

from pathlib import Path
from typing import Literal

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.config.paths import PACKAGE_ROOT
from promptpotter.domain.layer_fold import Layer, fold_layers, rules_of
from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.store.io import read_yaml_optional
from promptpotter.infrastructure.store.lines import derived
from promptpotter.shared.errors import FileKind, FileUnreadableError, validation_reason

CATALOGUE_FILE = "model_catalogue.yaml"
SHIPPED_CATALOGUE = PACKAGE_ROOT / "assets" / CATALOGUE_FILE


type MenuSeat = Literal["task", "optimizer"]


class Profile(FrozenModel):
    """Measured, so it only narrows. A profile IS the claim that this model reasons: an
    unprofiled model is never assumed to."""

    # Below this a reasoning model spends its whole output budget thinking and emits nothing.
    min_max_tokens: int = 0
    refuses_efforts: frozenset[str] = frozenset()
    # Never subtracted, only reported. `None` is unprobed; `frozenset()` is probed, all distinct.
    indistinct_efforts: frozenset[str] | None = None
    # The hosts a gateway answers it on at each seat, and no other: hosts of one model disagree systematically. A task
    # sends one prompt over row after row, so its cheapest host is the one that sells repeated text cheap.
    default_route: dict[MenuSeat, tuple[str, ...]] = Field(default_factory=dict)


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

    @property
    def measured(self) -> Profile:
        return self.profile or Profile()


class CatalogueFile(FrozenModel):
    models: dict[str, CatalogueRow] = Field(default_factory=dict)
    # Per model as sent, `:nitro` included; a host's ``None`` withdraws it from the seat.
    menu: dict[str, dict[MenuSeat, tuple[str, ...] | None]] = Field(default_factory=dict)


CATALOGUE_SHAPE = TypeAdapter(CatalogueFile)


def host_catalogue(home: Path) -> Path:
    return home / CATALOGUE_FILE


def catalogue_files(home: Path) -> tuple[Path, Path]:
    """What every table derived from the catalogue stands on: a host edit re-reads it."""
    return SHIPPED_CATALOGUE, host_catalogue(home)


def _read(path: Path) -> CatalogueFile:
    """Authored, so a row that does not load refuses, naming the file and its key."""
    try:
        read = CATALOGUE_SHAPE.validate_python(read_yaml_optional(path) or {})
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.STORED_CONFIG, path=str(path), reason=validation_reason(exc, shown=3)
        ) from exc
    return CatalogueFile(models={normalize_model_id(m): row for m, row in read.models.items()}, menu=read.menu)


def _laid(home: Path) -> CatalogueFile:
    layers = [Layer(str(path), _read(path).model_dump(exclude_unset=True)) for path in catalogue_files(home)]
    return CATALOGUE_SHAPE.validate_python(fold_layers(rules_of(CatalogueFile), layers).document)


def catalogue(home: Path) -> CatalogueFile:
    """As laid under `home`'s host file, its rows keyed by the normalized ``org/model`` id."""
    return derived(("model catalogue", host_catalogue(home)), of=catalogue_files(home), compute=lambda: _laid(home))


def model_row(home: Path, model: str) -> CatalogueRow:
    """*model*'s row; one stating nothing where none is filed."""
    return catalogue(home).models.get(normalize_model_id(model)) or CatalogueRow()
