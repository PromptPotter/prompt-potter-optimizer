"""The API's shape as one digest: every answer names it (`x-served-contract`, each stream frame), and a page holds
the one it was built against, so it knows when the server moved past it."""

import enum
import inspect
import typing
from collections.abc import Iterable

from fastapi.routing import APIRoute
from pydantic import BaseModel

from promptpotter.presentation.api.deps import CallerDep, JobRegistryDep
from promptpotter.shared.hashing import stable_hash


def served_contract(routes: Iterable[APIRoute], *answers: type) -> str:
    """Each route's params and answer and *answers*, with every type of ours they reach. Read off our own types, never
    the OpenAPI document: it costs a start two seconds, and moves with the FastAPI that wrote it."""
    reached: dict[str, object] = {}

    def said(hint: typing.Any) -> object:
        if isinstance(hint, typing.TypeAliasType):
            return said(hint.__value__)
        origin, args = typing.get_origin(hint), typing.get_args(hint)
        if origin is typing.Annotated:
            return said(args[0])
        if origin is typing.Literal:
            return [str(arg) for arg in args]
        if args:
            return [str(origin), *map(said, args)]
        name = f"{hint.__module__}.{hint.__qualname__}" if isinstance(hint, type) else repr(hint)
        if isinstance(hint, type) and hint.__module__.startswith("promptpotter") and name not in reached:
            reached[name] = None  # held before its fields are walked: a type may reach itself
            reached[name] = _members(hint)
        return name

    def _members(owner: type) -> object:
        if issubclass(owner, enum.Enum):
            return [str(member.value) for member in owner]
        fields = {name: said(hint) for name, hint in typing.get_type_hints(owner).items()}
        if issubclass(owner, BaseModel):
            for name, computed in owner.model_computed_fields.items():
                fields[name] = said(typing.get_type_hints(computed.wrapped_property.fget)["return"])
        return fields

    shape: list[object] = [said(answer) for answer in answers]
    for route in routes:
        params = inspect.signature(route.endpoint).parameters.values()
        asked = [(p.name, said(p.annotation)) for p in params if p.annotation not in (CallerDep, JobRegistryDep)]
        shape.append((sorted(route.methods or ()), route.path, asked, said(vars(route)["response_model"])))
    return stable_hash([shape, reached], length=16)
