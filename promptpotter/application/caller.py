"""Who a door's call runs as."""

from dataclasses import dataclass, replace

from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.infrastructure.identity.accounts import IdentityBundle, SignIn, still_carried
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.identity import Carrier


@dataclass(frozen=True, slots=True)
class Caller:
    """Stores built from ONE `IdentityContext`, the job registry a server process holds (attached
    from the stores where the door holds none, the dispatcher's rule), and the sign-in the door's
    install configured (none at a terminal), which re-reads the carrier its identity came by at each
    read of a stream (none where nothing was presented: the terminal, a server whose auth is off)."""

    stores: Stores
    attached: JobRegistry | None = None
    signing: IdentityBundle | None = None
    carrier: Carrier | None = None

    @property
    def providers(self) -> tuple[str, ...]:
        return () if self.signing is None else tuple(self.signing.config.configured)

    def still_signed(self) -> SignIn | None:
        """What the identity it was opened as stands on; ``None`` once it no longer does (`accounts.py::still_carried`)."""
        if self.signing is None or self.carrier is None:
            return SignIn()
        return still_carried(self.stores.identity, self.carrier, self.signing)

    @classmethod
    def holding(cls, stores: Stores) -> Caller:
        """A process of its own: it holds the registry its launches' watchers ride for its life."""
        return cls(stores, JobRegistry.attach(stores.jobs_dir))

    def reading(self) -> Caller:
        """The same reader behind a surface that files nothing, so no read answered it offers an act."""
        identity = replace(self.stores.identity, capabilities=frozenset())
        return replace(self, stores=replace(self.stores, identity=identity))

    @property
    def jobs(self) -> JobRegistry:
        return self.attached or JobRegistry.attach(self.stores.jobs_dir)
