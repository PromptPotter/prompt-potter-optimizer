import importlib
import pkgutil
import typing
from collections.abc import Iterator

from promptpotter.connectors.protocol import Connector
from promptpotter.domain.connector import ConnectorExecution
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.plugin_registry import Registry, built_in_origin

ENTRY_POINT_GROUP = "promptpotter.connectors"
"""Published: renaming it un-registers every third-party plugin at once."""


def _validate(c: object, origin: str) -> Connector:
    if not isinstance(c, Connector):
        raise RuntimeError(f"[{origin}] resolved to {type(c).__name__}, not a Connector.")
    where = f"connector {c.name!r} [{origin}]"
    if c.name != c.name.lower():
        raise RuntimeError(f"{where}: a connector's name is lowercase.")
    hooks = {"wire_adapter": c.wire_adapter, "session_factory": c.session_factory}
    for hook, fn in hooks.items():
        if not callable(fn):
            raise RuntimeError(f"{where}: {hook} is not callable.")
    if c.owns_panel != (c.experiment_model is not None) or (
        (c.resolve_experiment or c.declared_panel_model) and not c.owns_panel
    ):
        raise RuntimeError(f"{where}: an owned panel, and only one, declares its experiment's and panel's models.")
    valid_execution = set(typing.get_args(ConnectorExecution))
    if c.execution not in valid_execution:
        raise RuntimeError(f"{where}: execution {c.execution!r} not in {valid_execution}.")
    if (c.execution == "in_process") != callable(c.in_process_run):
        raise RuntimeError(
            f"{where}: execution={c.execution!r} requires in_process_run "
            f"{'set' if c.execution == 'in_process' else 'unset'}."
        )
    if c.execution == "in_process" and c.auth_token is not None:
        raise RuntimeError(f"{where}: execution='in_process' has no wire — drop auth_token.")
    if (c.execution == "remote_http") != (c.endpoint is not None):
        raise RuntimeError(
            f"{where}: execution={c.execution!r} requires endpoint "
            f"{'set' if c.execution == 'remote_http' else 'unset'}."
        )
    if (c.upload_chain is not None) != bool(c.says):
        raise RuntimeError(f"{where}: a connector serving uploads, and only one, states what it `says`.")
    if c.cells_hold_the_machine and c.execution != "in_process":
        raise RuntimeError(f"{where}: cells_hold_the_machine needs execution='in_process'.")
    if c.compose_overlay is not None and not c.cells_hold_the_machine:
        raise RuntimeError(f"{where}: compose_overlay needs cells_hold_the_machine.")
    if c.round_trip_is_latency and c.execution != "remote_http":
        raise RuntimeError(f"{where}: core clocks an in-process cell — drop round_trip_is_latency.")
    if c.self_optimization and not origin.startswith(built_in_origin("promptpotter.application.")):
        raise RuntimeError(f"{where}: only an application built-in is the recursion.")
    return c


def _builtins() -> Iterator[tuple[str, object]]:
    here = [f"{__name__}.{m.name}" for m in pkgutil.iter_modules(__path__) if m.name != "protocol"]
    for name in here:
        module = importlib.import_module(name)
        yield module.__name__, getattr(module, "CONNECTOR", None)


# The recursion's connector is the application's (`application/inner/spawn.py`), registered
# where it completes its registries: this package imports nothing of it (`scripts/gatehouse/layering.py::_LAYERING`).
CONNECTORS = Registry(ENTRY_POINT_GROUP, _builtins, _validate)


def upload_choices() -> dict[str, Connector]:
    """Every connector an uploaded table may run on, by its name."""
    return {name: c for name, c in sorted(CONNECTORS.table.items()) if c.upload_chain is not None}


def uploading(name: str) -> Connector:
    """The connector an uploaded table runs on, by its name: one of `upload_choices`, or refused."""
    if (chosen := (choices := upload_choices()).get(name)) is None:
        offered = "; ".join(f"{n} ({c.says})" for n, c in choices.items())
        raise OperatorInputError(f"connector {name!r} does not serve an uploaded table; one of: {offered}.")
    return chosen
