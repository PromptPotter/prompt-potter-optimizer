"""The wallet door: the host coupon and the one payer rule ([decisions.md](../../../docs/decisions.md)
§ 0003), below the connectors so a cell's sends go through it too. Every send carries its key from
here (`sending_key`), none from the process environment; what the coupon has left is DERIVED from
its face less what the account's book says the box's keys paid in its window (`money_admit.py::Coupon.of`)."""

from collections.abc import Iterable

from promptpotter.config.settings import settings
from promptpotter.domain.connector import CellConnector
from promptpotter.domain.money_admit import AccountWallet, Coupon, CouponTerms, ProviderSend
from promptpotter.domain.spend import Budget, KeySource, draws_coupon
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient
from promptpotter.infrastructure.llm.registry import get_llm_client, host_key, host_key_attr
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import bound_account, held
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import TenantApiKeyStore


def coupon_terms(*, host: bool) -> CouponTerms:
    """What the account's coupon reads beside its book: the box's default face, which a grant on the book replaces,
    drawing on the account's whole life; whether the account runs the box (*host*); the grace an unpriced bill is
    lent."""
    face = Budget(usd=settings.HOST_COUPON.usd, tokens=settings.HOST_COUPON.tokens)
    return CouponTerms(default_face=face, host=host, grace_usd=settings.UNPRICED_GRACE_USD)


def paying_key(keys: TenantApiKeyStore, provider: str) -> ProviderKey | None:
    """THE payer rule: the account's own key for *provider*, else the box's; ``None`` where
    neither holds one. Where the run names a key (`CampaignConfig.keys`), that one or ``None``.
    Every send, admission, the free tier and `/auth/coupon` ask it."""
    name = keys.named.get(provider)
    own = keys.load().get(provider if name is None else f"{provider}/{name}")
    if own is not None:
        return ProviderKey(own.secret, "user")
    return host_key(provider) if name is None else None


def provider_send(keys: TenantApiKeyStore, provider: str) -> ProviderSend:
    key = paying_key(keys, provider)
    return ProviderSend(provider, None if key is None else key.paid_by, host_key_attr(provider))


def account_stores(what: str) -> Stores:
    return held(bound_account(what), Stores)


def cells_paid_by(connector: CellConnector, providers: Iterable[str | None], *, stores: Stores | None) -> KeySource:
    """THE payer of *connector*'s cells sending on *providers*, by `sending_key`'s rule: a cell that
    is one send goes out on the box's keys, reading no account; one keying its own sends pays each per `paying_key`
    on the keys of *stores* (outside a run) or the bound account, so the account pays it only where its own key
    pays each provider it names, and it names one."""
    if not connector.holds_own_sends:
        return "host"
    keys = (account_stores("a backend's cells") if stores is None else stores).api_keys
    paid = {None if p is None else provider_send(keys, p).payer for p in providers}
    return "user" if paid == {"user"} else "host"


def sending_key(provider: str) -> ProviderKey:
    """The key a send under the bound account goes out on, a library's included: `paying_key`'s,
    refused where the box's key would pay past what the run took of the allowance, or none
    exists; one past its own purse too refuses the send at its admission, as that purse."""
    what = f"a send on {provider}"
    stores = account_stores(what)
    keys = stores.api_keys
    if (key := paying_key(keys, provider)) is None:
        raise provider_send(keys, provider).unpaid()
    book = require_spend_book(what).root()
    # Past what settled alone: room the sends out fill is the hold door's to wait for.
    left = book.reserve.less(book.count(host=True).counted) if draws_coupon(key.paid_by) else None
    if left is not None and left.run_out and book.exhausted() is None:
        money, terms = stores.charges.money(), coupon_terms(host=stores.identity.host)
        held = money.held_back((book.hold_id,))
        raise AccountWallet(Coupon.of(money, terms), left.budget, grace_usd=terms.grace_usd, held=held).refused(
            provider_send(keys, provider), what="this job"
        )
    return key


def keyed_client(provider: str) -> OpenAICompatibleClient:
    key = sending_key(provider)
    return get_llm_client(provider, key, account_stores(f"a send on {provider}").root)
