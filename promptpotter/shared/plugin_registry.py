import functools
from collections.abc import Callable, Iterable, Iterator, Mapping
from importlib.metadata import EntryPoint, EntryPoints, entry_points
from types import MappingProxyType
from typing import ClassVar, Protocol

from promptpotter.shared.errors import OperatorInputError

BUILT_IN = "built-in"


def built_in_origin(where: str) -> str:
    return f"{BUILT_IN}: {where}"


class _Named(Protocol):
    @property
    def name(self) -> str: ...


@functools.cache
def _installed_entry_points() -> EntryPoints:
    return entry_points()


def _origin(ep: EntryPoint) -> str:
    return f"{ep.dist.name if ep.dist else 'unknown distribution'}: {ep.value}"


# What a plugin on a group an earlier release read moves to.
_MOVED = {
    "promptpotter.matchers": "register a `Function` under promptpotter.functions",
    "promptpotter.judges": "write the judge's model call in an evaluator part, or a function under promptpotter.functions",
    "promptpotter.optimizer_runtimes": "register each member under promptpotter.optimizer_nodes",
}


def refuse_unread_groups() -> None:
    """Every registry stands: a plugin on a ``promptpotter.*`` group none reads would be skipped in silence."""
    for ep in _installed_entry_points():
        if ep.group.startswith("promptpotter.") and ep.group not in Registry.groups:
            moved = _MOVED.get(ep.group, f"the groups read are {', '.join(sorted(Registry.groups))}")
            raise RuntimeError(
                f"{ep.group} entry point {ep.name!r} [{_origin(ep)}] is on a group PromptPotter does not read: {moved}. "
                "Uninstall or fix that package."
            )


def load_plugins(group: str) -> Iterator[tuple[str, str, object]]:
    for ep in _installed_entry_points().select(group=group):
        origin = _origin(ep)
        try:
            obj = ep.load()
        except Exception as exc:
            raise RuntimeError(
                f"{group} entry point {ep.name!r} [{origin}] failed to import: {exc!r}. Uninstall or fix that package. "
                "PromptPotter does not start with a plugin it cannot load, because a skipped one comes back later as "
                "an unexplained 'not registered'."
            ) from exc
        yield ep.name, origin, obj


class Registry[M: _Named]:
    """Members by their own ``name``, loaded on first read; rules: ``connectors/CLAUDE.md``."""

    # Every group some registry reads.
    groups: ClassVar[set[str]] = set()

    def __init__(
        self, group: str, builtins: Callable[[], Iterable[tuple[str, object]]], validate: Callable[[object, str], M]
    ) -> None:
        self.group = group
        self.groups.add(group)
        self._builtins = builtins
        self._validate = validate
        self._above: tuple[tuple[str, object], ...] = ()

    @functools.cached_property
    def _loaded(self) -> tuple[Mapping[str, M], Mapping[str, str]]:
        table: dict[str, M] = {}
        origins: dict[str, str] = {}

        def add(member: M, origin: str, label: str) -> None:
            if member.name in table:
                raise RuntimeError(
                    f"{self.group}: {member.name!r} declared twice: [{origins[member.name]}] and [{origin}]."
                )
            table[member.name] = member
            origins[member.name] = label

        for where, obj in (*self._builtins(), *self._above):
            origin = built_in_origin(where)
            add(self._validate(obj, origin), origin, BUILT_IN)
        built_in = frozenset(table)

        for label, origin, obj in load_plugins(self.group):
            member = self._validate(obj, origin)
            if member.name in built_in:
                raise RuntimeError(
                    f"{self.group} entry point {label!r} [{origin}] declares {member.name!r}, "
                    "which ships with PromptPotter. A plugin may not replace a built-in: which "
                    "object answers a built-in key is read by name inside the loop. Rename it."
                )
            add(member, origin, origin)
        return MappingProxyType(table), MappingProxyType(origins)

    def complete(self, *above: tuple[str, object]) -> None:
        """Loads now, so a member that cannot load stops the boot rather than the first read.
        *above*: built-ins of a layer this one may not import, each by its module; a table read
        before they register is a table missing them, and refuses."""
        if above != self._above:
            if "_loaded" in self.__dict__:
                raise RuntimeError(f"{self.group}: read before its built-ins from above registered.")
            self._above = above
        _ = self._loaded

    @property
    def table(self) -> Mapping[str, M]:
        return self._loaded[0]

    @property
    def origins(self) -> Mapping[str, str]:
        return self._loaded[1]

    def get(self, name: str) -> M:
        """A name an author wrote: one not registered refuses typed (a 422), naming the set."""
        table, origins = self._loaded
        if name not in table:
            known = ", ".join(f"{k} [{origins[k]}]" for k in sorted(table)) or "(none)"
            raise OperatorInputError(f"{name!r} is not registered in {self.group}. Known: {known}")
        return table[name]
