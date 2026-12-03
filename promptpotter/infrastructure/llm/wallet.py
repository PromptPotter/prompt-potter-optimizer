"""The wallet door: the host coupon and the one payer rule ([decisions.md](../../../docs/decisions.md)
§ 0003), below the connectors so a cell's sends go through it too.

Every send on a provider carries its key from here (`sending_key`), the account's own key for it,
else the box's, which the host's coupon meters; a library's send is handed it too, and none reads
the process environment. What the coupon has left is DERIVED, from the face (`grant.json`, else the box's
default) less what the account's charges since the grant say the box's keys paid; nothing counts
it down.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from promptpotter.config.settings import settings
from promptpotter.domain.connector import CellConnector
from promptpotter.domain.money_admit import AccountWallet, Coupon, ProviderSend
from promptpotter.domain.spend import Budget, KeySource, draws_coupon
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient
from promptpotter.infrastructure.llm.registry import get_llm_client, host_key, host_key_attr
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import bound_account, held
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.wallet_store import CouponGrant, HeldKey
from promptpotter.shared.errors import NoApiKeyError


def face_of(grant: CouponGrant | None, *, host: bool) -> Budget:
    """Per unit, what the box's keys may pay for an account over its life; unset is unbounded."""
    if host:
        return Budget()
    if grant is not None:
        return grant.face
    return Budget(usd=settings.HOST_COUPON.usd, tokens=settings.HOST_COUPON.tokens)


def read_coupon(stores: Stores) -> Coupon:
    """The box's default coupon draws on the account's whole life, a grant from its `granted_at`."""
    grant = stores.grant.load()
    since = None if grant is None else grant.granted_at
    return Coupon(
        face=face_of(grant, host=stores.identity.host),
        spent=account_bill(stores.charges, since=since).host,
    )


def paying_key(keys: Mapping[str, HeldKey], provider: str) -> ProviderKey | None:
    """THE payer rule: the account's own key for *provider*, else the box's; ``None`` where
    neither holds one. Every send, admission, the free tier and `/auth/coupon` ask it."""
    own = keys.get(provider)
    if own is not None:
        return ProviderKey(own.secret, "user")
    return host_key(provider)


def provider_send(keys: Mapping[str, HeldKey], provider: str) -> ProviderSend:
    key = paying_key(keys, provider)
    return ProviderSend(provider, None if key is None else key.paid_by, host_key_attr(provider))


def account_stores(what: str) -> Stores:
    """The bound account, as the stores its sends draw on."""
    return held(bound_account(what), Stores)


def cells_paid_by(
    stores: Stores, connector: CellConnector, providers: Iterable[str | None]
) -> KeySource:
    """THE payer of *connector*'s cells sending on *providers*, by `sending_key`'s rule: a cell that
    is one send goes out on the box's keys; one keying its own sends pays each per `paying_key`,
    so the account pays it only where its own key pays each provider it names, and it names one."""
    if not connector.holds_own_sends:
        return "host"
    keys = stores.api_keys.load()
    paid = {None if p is None else provider_send(keys, p).payer for p in providers}
    return "user" if paid == {"user"} else "host"


def unpaid(provider: str) -> NoApiKeyError:
    """THE refusal of a send on *provider* that no key pays."""
    return NoApiKeyError(provider=provider, key=host_key_attr(provider))


def sending_key(provider: str) -> ProviderKey:
    """The key a send under the bound account goes out on, a library's included: `paying_key`'s,
    refused where the box's key would pay past what the allowance reserved the run, or none
    exists; one its ceiling sized refuses the send at its admission, as that ceiling."""
    what = f"a send on {provider}"
    stores = account_stores(what)
    key = paying_key(stores.api_keys.load(), provider)
    if key is None:
        raise unpaid(provider)
    book = require_spend_book(what).root()
    if (
        draws_coupon(key.paid_by)
        and (left := book.coupon_left()).run_out
        and not book.reserve_is_own()
    ):
        raise AccountWallet(
            read_coupon(stores), left.budget, grace_usd=settings.UNPRICED_GRACE_USD
        ).refused(ProviderSend(provider, key.paid_by, host_key_attr(provider)), what="this account")
    return key


def keyed_client(provider: str) -> OpenAICompatibleClient:
    key = sending_key(provider)
    return get_llm_client(provider, key, account_stores(f"a send on {provider}").root.pacings)
