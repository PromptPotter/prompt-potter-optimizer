import codecs
import locale
import re
import tomllib
from functools import cache
from importlib.metadata import version
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, PositiveFloat, SecretStr, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from promptpotter.config.paths import env_file_path, os_user_dir, source_checkout_root

# Carries `N8N_WEBHOOK_SECRET` to every n8n webhook this app calls: one Header Auth credential.
N8N_WEBHOOK_HEADER = "X-Webhook-Secret"


class HostCoupon(BaseModel):
    """What each sign-in (one Google or GitHub account) may send on THIS box's keys for life, never per day: deleting
    the account does not refill it. The box's operator is exempt, and an account's own grant replaces the face."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    # `null` leaves a unit unbounded.
    usd: float | None = 0.30
    # Sized ABOVE what the USD face buys on the cheapest model: re-derive it whenever that moves.
    tokens: int | None = 5_000_000


def _app_version() -> str:
    """A checkout reads `pyproject.toml` itself: editable-install metadata goes stale on a bump."""
    checkout = source_checkout_root()
    if checkout is not None:
        with (checkout / "pyproject.toml").open("rb") as f:
            return str(tomllib.load(f)["project"]["version"])
    return version("promptpotter")


APP_VERSION: str = _app_version()

# The release numbers PyPI orders this package by (PEP 440's final, `a`/`b`/`rc` and `.dev` forms).
RELEASE_PATTERN = r"^(\d+(?:\.\d+)*)(?:(a|b|rc)(\d+))?(?:\.dev(\d+))?$"
_PRE_PHASES = ("a", "b", "rc")


def release_order(release: str) -> tuple[tuple[int, ...], tuple[int, int], tuple[int, int]]:
    """The one release order, PEP 440's: `X.devN` < `XaN` < `XbN` < `XrcN` < `X`, and `1.0` is `1.0.0`. Every
    reader asking "is this release later" sorts by it, so a prerelease above the latest final reads later."""
    match = re.match(RELEASE_PATTERN, release)
    if match is None:
        raise ValueError(f"{release!r} is no release number")
    numbers, phase, pre, dev = match.groups()
    parts = [int(part) for part in numbers.split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    if phase is not None:
        pre_key = (_PRE_PHASES.index(phase), int(pre))
    else:
        pre_key = (-1, 0) if dev is not None else (len(_PRE_PHASES), 0)
    return tuple(parts), pre_key, (0, int(dev)) if dev is not None else (1, 0)


# Bumping it re-prompts every user for consent; keep in sync with the site's /terms + /privacy.
TERMS_VERSION: str = "2026-12-27"

# Seconds a writer waits on a held file lock before raising; an OS lock dies with its holder.
LOCK_TIMEOUT: float = 5.0

_ORIGIN = re.compile(r"https?://[A-Za-z0-9.-]+(:\d{1,5})?")
# A client sends `Host: host` and `Origin: scheme://host` at its scheme's own port: an origin naming it matches neither.
_DEFAULT_PORT = {"http": 80, "https": 443}

# The install's env file, read once as this module imports; first-run setup writes it here.
ENV_FILE = env_file_path()


@cache
def desk_key_file() -> Path:
    """The per-user key file an install naming no `BOX_KEY_FILE` seals under (`sealing.py::key_path`):
    read once, at first use, so the import never fails under a unit whose environment names no home."""
    return os_user_dir("config") / "box.key"


class EnvBlock(BaseSettings):
    """A block of the install's env file: `Settings`, or a connector's own, by its `env_prefix`."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, case_sensitive=True, extra="ignore")

    def model_post_init(self, _context: object) -> None:
        ENV_BLOCKS.append(self)


# Every block read, each `SecretStr` field the log redactor's (`log_redaction.py::_secret_values`).
ENV_BLOCKS: list[EnvBlock] = []


class Settings(EnvBlock):
    # `off` runs every request as the CLI's on-disk identity: a local harness, never a served box.
    PROMPTPOTTER_AUTH: Literal["on", "off"] = "on"

    # A fork edits `deploy-linux/deploy.config`'s brand block; `brand-env.sh` mirrors it here.
    BRAND_SHORT_NAME: str = "PromptPotter"
    BRAND_SERVICE_NAME: str = "PromptPotter Optimizer"
    BRAND_DOCS_URL: str = "https://github.com/PromptPotter/prompt-potter-optimizer"

    # The install's own public origin, ONE `scheme://host[:port]`, lowercased as a `Host` header arrives: the one
    # host the MCP door admits and an origin CORS answers. A box's `brand-env.sh` writes it from `PUBLIC_HOSTNAME`.
    PUBLIC_ORIGIN: str = ""
    # Comma-separated exact OTHER origins CORS answers: a credentialed app answers no `*`, path or pattern.
    ALLOWED_ORIGINS: str = ""

    @field_validator("PUBLIC_ORIGIN", "ALLOWED_ORIGINS")
    @classmethod
    def _exact_origins(cls, value: str, info: ValidationInfo) -> str:
        one = info.field_name == "PUBLIC_ORIGIN"
        origins = [o for o in map(str.strip, [value] if one else value.split(",")) if o]
        if loose := [o for o in origins if not _ORIGIN.fullmatch(o)]:
            said = "one scheme://host[:port] origin" if one else "scheme://host[:port] origins only"
            raise ValueError(f"{info.field_name} takes {said}, not {loose}")
        if defaulted := [o for o in origins if (at := urlsplit(o.lower())).port == _DEFAULT_PORT[at.scheme]]:
            raise ValueError(f"{info.field_name} names its scheme's default port, which no client sends: {defaulted}")
        return value.strip().lower() if one else value

    @property
    def public_host(self) -> str | None:
        """As a `Host` header names it: the port included."""
        return urlsplit(self.PUBLIC_ORIGIN).netloc or None

    @property
    def cors_origins(self) -> list[str]:
        others = (origin.strip() for origin in self.ALLOWED_ORIGINS.split(","))
        return [*filter(None, [self.PUBLIC_ORIGIN]), *(o for o in others if o and o != self.PUBLIC_ORIGIN)]

    # `SecretStr` IS the secrecy: the log redactor scrubs every such field whatever its name, and no repr shows one.
    OPENAI_API_KEY: SecretStr = SecretStr("")
    ANTHROPIC_API_KEY: SecretStr = SecretStr("")
    GROQ_API_KEY: SecretStr = SecretStr("")
    OPENROUTER_API_KEY: SecretStr = SecretStr("")

    # provider -> [rpm, tpm] per rolling 60s; a missing provider or a null slot is unthrottled.
    RATE_LIMITS: dict[str, list[int | None]] = {}

    # THE switch: the viewers the host account's runs are sent to (`projections/trace_sender.py`), comma-separated.
    # A key or an address below switches nothing on.
    TRACE_VIEWERS: Annotated[tuple[Literal["langfuse", "mlflow"], ...], NoDecode] = ()

    @field_validator("TRACE_VIEWERS", mode="before")
    @classmethod
    def _named(cls, value: object) -> object:
        return [name for name in map(str.strip, value.split(",")) if name] if isinstance(value, str) else value

    LANGFUSE_PUBLIC_KEY: SecretStr = SecretStr("")
    LANGFUSE_SECRET_KEY: SecretStr = SecretStr("")
    LANGFUSE_HOST: str = ""
    # Secret, since an address may carry its user and password.
    MLFLOW_TRACKING_URI: SecretStr = SecretStr("")

    # The box key's file, which seals every account's held keys and makes each deleted one's fingerprint
    # (`identity/sealing.py`): never under the data root. On the box, the unit's credential (`%d/box.key`); unset, a
    # per-user one.
    BOX_KEY_FILE: str = ""

    # Once a day per process, one GET to pypi.org naming this version: is a security fix or a newer
    # release out (`application/release_notice.py`). Off under the suite, the gate and the offline run.
    RELEASE_CHECK: bool = True

    # Rejects binary/Office uploads at ingest: xlsx is a macro / zip-bomb / XXE vector.
    HARDENED_MODE: bool = False

    # Comma-separated install datasets a non-host account sees; unset, all of them (a developer's install).
    DATASET_OFFER: str = ""

    @property
    def dataset_offer(self) -> frozenset[str] | None:
        names = frozenset(n.strip() for n in self.DATASET_OFFER.split(",") if n.strip())
        return names or None

    # Empty: each account's archive is its own. A name: one install-owned archive home every account
    # files into and replays from, disclosing what each ran to the others (docs/decisions.md § 0008).
    SHARED_ARCHIVE: str = ""

    # `own`: an account sees another's slots only as a count — a box anyone can sign up to. The host sees all.
    MACHINE_STATUS_SCOPE: Literal["own", "all"] = "own"

    # The host's VERIFIED email, whichever provider verified it. Unset: no browser sign-in can
    # claim the box, and it has no admin identity.
    HOST_ADMIN_EMAIL: str = ""

    # A campaign id in the host's account: the exhibit every account with "Try & learn" on reads,
    # and follows while it has nothing running (`application/exhibit.py`). Unset: no exhibit.
    EXHIBIT_CAMPAIGN: str = ""

    # Accounts on disk at one time, the host's included, past which no new sign-in opens one; 0 closes sign-up.
    # Times the coupon's face, the most those may spend of the host's: a deletion frees a place for the next stranger.
    MAX_ACCOUNTS: int = 100

    # Declared here, never read from `os.environ`: a bare environ read ignores `env_file_path()`.
    ADMIN_BOT_TELEGRAM_TOKEN: SecretStr = SecretStr("")
    ADMIN_BOT_CHAT_ID: str = ""
    ADMIN_BOT_PASSPHRASE: SecretStr = SecretStr("")
    # A webhook URL is an address, not a credential: each webhook checks `N8N_WEBHOOK_SECRET`.
    N8N_SIGNUP_WEBHOOK_URL: SecretStr = SecretStr("")
    N8N_TRAIL_WEBHOOK_URL: SecretStr = SecretStr("")
    # The one secret of every n8n webhook this app calls, sent as `N8N_WEBHOOK_HEADER`.
    N8N_WEBHOOK_SECRET: SecretStr = SecretStr("")

    # A JSON object, like RATE_LIMITS; a unit left out keeps its default.
    HOST_COUPON: HostCoupon = HostCoupon()

    # Each described where it is listed, in `.env.example`, as `QUEUE_MAX_WAIT_S` is.
    UNPRICED_GRACE_USD: float = 0.10
    USER_RATE_BURST: int = 5
    USER_RATE_PER_MIN: PositiveFloat = 1.0

    # The machine's ceiling, not an allowance: the campaigns it admits at once, read live (`JobRegistry.attach`).
    MACHINE_RUN_CAPACITY: int = 3
    QUEUE_MAX_WAIT_S: float = 6 * 3600.0


settings = Settings()


def auth_is_open() -> bool:
    """Only ever said: a box with no sign-in provider configured answers 401, never opens."""
    return settings.PROMPTPOTTER_AUTH == "off"


def non_utf8_encoding() -> str | None:
    name = codecs.lookup(locale.getpreferredencoding(False)).name
    return None if "utf-8" in name else name


__all__ = [
    "APP_VERSION",
    "ENV_BLOCKS",
    "LOCK_TIMEOUT",
    "TERMS_VERSION",
    "EnvBlock",
    "Settings",
    "auth_is_open",
    "non_utf8_encoding",
    "settings",
]
