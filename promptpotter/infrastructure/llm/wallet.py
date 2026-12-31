"""The wallet door: the host coupon and the one payer rule ([decisions.md](../../../docs/decisions.md)
§ 0003), below the connectors so a cell's sends go through it too. Every send carries its key from
here (`sending_key`), none from the process environment; what the coupon has left is DERIVED from
its face less what the account's book says the box's keys paid in its window (`money_admit.py::Coupon.of`)."""

from collections.abc import Iterable, Mapping
from pathlib import Path

from promptpotter.config.settings import ENV_FILE, settings
from promptpotter.domain.connector import CellConnector
from promptpotter.domain.money_admit import AccountWallet, Coupon, CouponTerms, ProviderSend
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.spend import HOST, Budget, KeySource, draws_coupon, key_named, key_provider
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient
from promptpotter.infrastructure.llm.registry import get_llm_client, host_key, host_key_attr, providers
from promptpotter.infrastructure.llm.spend_book import CallLabel, require_spend_book
from promptpotter.infrastructure.run_scope import bound_account, held, run_scope
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.identity import HOST_ACCOUNT_ID


def coupon_terms(*, host: bool) -> CouponTerms:
    """What the account's coupon reads beside its book: the box's default face, which a grant on the book replaces,
    drawing on the account's whole life; whether the account runs the box (*host*); the grace an unpriced bill is
    lent."""
    face = Budget(usd=settings.HOST_COUPON.usd, tokens=settings.HOST_COUPON.tokens)
    return CouponTerms(default_face=face, host=host, grace_usd=settings.UNPRICED_GRACE_USD)


def key_ring(stores: Stores) -> list[str]:
    """Every key a campaign of the account may name (`CampaignConfig.keys`), the account's own first."""
    return [*sorted(stores.api_keys.load()), *(f"{p}/{HOST}" for p in sorted(providers()) if host_key(p) is not None)]


def start_keys(stores: Stores) -> dict[str, str]:
    """Per provider any key pays, the one a new campaign files (`CampaignConfig.keys`): the one the account marked, else
    its first, else the box's."""
    ring, user = key_ring(stores), stores.users.load()
    first = {key_provider(key): key for key in reversed(ring)}
    return first if user is None else first | {p: key for p, key in user.keys.items() if key in ring}


def paying_key(stores: Stores, laid: Mapping[str, str], place: str, provider: str) -> ProviderKey | None:
    """THE payer rule of a send at *place* (`CallLabel.place`) on *provider*: the key *laid* (`CampaignConfig.keys`)
    names nearest it, or ``None`` where it names none or that is not held. Every send, admission and the free tier ask
    it."""
    if (named := key_named(laid, place, provider)) == f"{provider}/{HOST}":
        return host_key(provider)
    own = None if named is None else stores.api_keys.load().get(named)
    return None if named is None or own is None else ProviderKey(own.secret, named)


def provider_send(stores: Stores, laid: Mapping[str, str], place: str, provider: str) -> ProviderSend:
    key, named = paying_key(stores, laid, place, provider), key_named(laid, place, provider)
    # Named on a server of one person alone: a filed refusal is read by whoever follows the exhibit.
    alone = stores.identity.tenant_id == HOST_ACCOUNT_ID and not settings.HOST_ADMIN_EMAIL
    env_file = ENV_FILE if alone else None
    return ProviderSend(provider, None if key is None else key.paid_by, host_key_attr(provider), named, env_file)


def account_stores(what: str) -> Stores:
    return held(bound_account(what), Stores)


def cell_places(connector: CellConnector, calls: Iterable[tuple[str, NodeCall]], home: Path) -> list[tuple[str, str]]:
    """Each place *connector*'s cells are paid at, sending their nodes' *calls*, and its provider, "" where one names
    none; none of a backend that answers on its own key."""
    keyed = calls if connector.holds_own_sends else ()
    return [(f"backend/{node}", connector.priced_as(call, home)[1] or "") for node, call in keyed]


def cells_paid_by(stores: Stores, laid: Mapping[str, str], places: Iterable[tuple[str, str]]) -> KeySource:
    """THE payer of a cell that sends at *places* (`cell_places`), each per `paying_key`: the account only where its own
    key pays every one; a backend that answers on its own key goes out on the box's."""
    paid = {(on and provider_send(stores, laid, at, on).payer) or HOST for at, on in places}
    return HOST if HOST in paid else min(paid, default=HOST)


def sending_key(label: CallLabel, provider: str) -> ProviderKey:
    """The key a send under the bound account goes out on, a library's included: `paying_key`'s,
    refused where the box's key would pay past what the run took of the allowance, or none
    exists; one past its own purse too refuses the send at its admission, as that purse."""
    what = f"a send on {provider}"
    stores = account_stores(what)
    laid = run_scope().keys
    if (key := paying_key(stores, laid, label.place, provider)) is None:
        raise provider_send(stores, laid, label.place, provider).unpaid()
    book = require_spend_book(what).root()
    # Past what settled alone: room the sends out fill is the hold door's to wait for.
    left = book.reserve.less(book.count(host=True).counted) if draws_coupon(key.paid_by) else None
    if left is not None and left.run_out and book.exhausted() is None:
        money, terms = stores.charges.money(), coupon_terms(host=stores.identity.host)
        held = money.held_back((book.hold_id,))
        raise AccountWallet(Coupon.of(money, terms), left.budget, grace_usd=terms.grace_usd, held=held).refused(
            provider_send(stores, laid, label.place, provider), what="this job"
        )
    return key


def keyed_client(label: CallLabel, provider: str) -> OpenAICompatibleClient:
    key = sending_key(label, provider)
    return get_llm_client(provider, key, account_stores(f"a send on {provider}").root)
