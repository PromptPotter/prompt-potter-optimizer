"""Ruff resolves ``BaseModel`` per file, so a subclass loses RUF012's exemption: write ``Field(default_factory=list)``."""

import copy
import threading
from collections.abc import Mapping
from typing import Annotated, Any, Literal, Self, cast

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, JsonValue
from pydantic_core import CoreSchema, to_json

_BUILDING = threading.RLock()


class StrictModel(BaseModel):
    # A validator builds on first use, so an import pays for no model the process never reads.
    model_config = ConfigDict(extra="forbid", defer_build=True)

    @classmethod
    def model_rebuild(cls, *, _parent_namespace_depth: int = 2, **asked: Any) -> bool | None:
        """One build at a time: pydantic empties a class while it builds it, and a second thread's use meanwhile
        reads its parent's schema."""
        with _BUILDING:
            return super().model_rebuild(_parent_namespace_depth=_parent_namespace_depth + 1, **asked)

    @classmethod
    def model_json_schema(cls, *args: Any, **asked: Any) -> dict[str, Any]:
        cls.model_rebuild()  # waits out another thread's build, which this reads past
        return super().model_json_schema(*args, **asked)

    def model_copy(self, *, update: Mapping[str, object] | None = None, deep: bool = False) -> Self:
        """A copy with *update* is VALIDATED, as a read is: an unknown key or a state a validator
        refuses raises. Only the update's keys join what was set."""
        if not update:
            return super().model_copy(deep=deep)
        if self.model_config.get("extra") != "allow" and (unknown := update.keys() - type(self).model_fields.keys()):
            raise ValueError(f"{type(self).__name__} has no field {sorted(unknown)}")
        # Fields alone: a model's `__iter__` also yields a `cached_property` it already computed.
        fields = {n: getattr(self, n) for n in type(self).model_fields} | (self.model_extra or {})
        held = copy.deepcopy(fields) if deep else fields
        copied = self.model_validate({**held, **update}, by_name=True)
        object.__setattr__(copied, "__pydantic_fields_set__", self.model_fields_set | update.keys())
        if self.__pydantic_private__ is not None:
            object.__setattr__(copied, "__pydantic_private__", dict(self.__pydantic_private__))
        return copied


class FrozenModel(StrictModel):
    model_config = ConfigDict(frozen=True)


class RequestBody(StrictModel):
    """A route's body (`main.py::request_bodies`)."""

    # Built at once: FastAPI builds a body's validator under a warning filter that a deferred build escapes.
    model_config = ConfigDict(defer_build=False)


def as_read(core: CoreSchema) -> CoreSchema:
    """A laid document dumps to what it reads, so its schema, both ways, is its core's less the serializer."""
    held = {k: as_read(v) if k == "schema" else v for k, v in core.items() if k != "serialization"}
    return cast(CoreSchema, held)


def filed_dump(model: BaseModel, *, mode: Literal["json", "python"] = "json", **narrowing: Any) -> dict[str, JsonValue]:
    """*model* as a file holds it: its fields alone. A computed field is a served word: it rides the served read
    and never a file, whose reader's model refuses it (`extra="forbid"`), nor a digest an identity is cut from."""
    return model.model_dump(mode=mode, **narrowing, exclude_computed_fields=True)


def filed_json(model: BaseModel, **narrowing: Any) -> str:
    """`filed_dump`'s rule in pydantic's own JSON, for the doors that file that form."""
    return model.model_dump_json(**narrowing, exclude_computed_fields=True)


def served_json(answer: object) -> bytes:
    """Each model dumps itself: `to_json` cannot take one whose class another thread is still building."""
    if isinstance(answer, list):
        return b"[" + b",".join(map(served_json, answer)) + b"]"
    if isinstance(answer, BaseModel):
        return answer.model_dump_json(by_alias=True).encode()
    return to_json(answer, by_alias=True, inf_nan_mode="null")


def _reject_bool(v: object) -> object:
    """Pydantic coerces a wire ``true`` to 1, which reads as "disarm" on a count and a $1 ceiling on a budget."""
    if isinstance(v, bool):
        raise ValueError("must be a number, not a boolean")
    return v


WireInt = Annotated[int, Field(strict=True)]
# `allow_inf_nan=False` refuses `+inf`, which PASSES a bare `ge=` bound and disarms a `spent >= cap` ceiling.
# The bound sits before the validator: after it, pydantic's JSON Schema writes a non-standard `ge`.
NonNegativeWireFloat = Annotated[float, Field(ge=0.0, allow_inf_nan=False), BeforeValidator(_reject_bool)]
PositiveWireFloat = Annotated[float, Field(gt=0.0, allow_inf_nan=False), BeforeValidator(_reject_bool)]

# One file's bound at every door: each transport reads one byte past it, and the bytes' own
# validation refuses that byte (`IngestUploadPayload.blob`, `draft_edit.py::UploadedFile`).
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
UPLOAD_READ_BYTES = MAX_UPLOAD_BYTES + 1
UploadBytes = Annotated[bytes, Field(max_length=MAX_UPLOAD_BYTES)]
