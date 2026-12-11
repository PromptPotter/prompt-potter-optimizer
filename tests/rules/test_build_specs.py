"""What moves the landing key (`scripts/build_specs.py::derived_landing_key`): a shipped member's knob
model, and a row-built one's data model, are shapes a manifest shadow holds, so a field either adds
moves the key and a reworded one does not."""

import copy
from typing import Any, cast

from build_specs import derived_landing_key
from pydantic import BaseModel, Field

from promptpotter.application.maintenance.landing import shipped_members
from promptpotter.application.optimizer_contract import NodeMember


def _widened(model: type[BaseModel], **added: Any) -> type[BaseModel]:
    """*model* subclassed under its own name with *added*'s fields (each a `Field`, `...` for a required one)."""
    return type(model.__name__, (model,), {"__annotations__": dict.fromkeys(added, int), **added})


def _key(member: str, models: Any) -> str:
    """The shipped set's key, member *member* given the class attributes *models* derives from its own."""

    def swapped(entry: object) -> object:
        if getattr(entry, "name", None) != member:
            return entry
        copied = copy.copy(entry)
        copied.__class__ = type(type(entry).__name__, (type(entry),), models(entry))
        return copied

    return derived_landing_key([(module, swapped(entry)) for module, entry in shipped_members()])


def test_a_knob_added_moves_the_key_and_a_reworded_one_does_not() -> None:
    # A key that stayed would land no shadow the release strands (accept-knobs, 12-11).
    shipped = derived_landing_key(shipped_members())
    (_, first), *_ = shipped_members()
    name = cast(NodeMember, first).name

    def knobs(**added: Any) -> str:
        return _key(name, lambda m: {"knobs": _widened(m.knobs, **added)})

    assert knobs() == shipped
    assert knobs(added=Field(...)) != shipped
    assert knobs(added=Field(1, description="a")) == knobs(added=Field(1, description="b")) != shipped


def test_a_field_added_to_a_row_built_members_data_moves_the_key() -> None:
    # `rewrite`'s `member_data` is a shadow's as much as its knobs are.
    shipped = derived_landing_key(shipped_members())
    assert _key("rewrite", lambda m: {"made_of": _widened(m.made_of)}) == shipped
    assert _key("rewrite", lambda m: {"made_of": _widened(m.made_of, added=Field(...))}) != shipped
