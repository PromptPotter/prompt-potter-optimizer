"""A held key opens only in its own account, and a lost box key is never replaced while a seal waits
(`promptpotter/infrastructure/identity/sealing.py`)."""

import json
from pathlib import Path

import pytest
from factories import fact_root, workspace
from pydantic import SecretStr
from rules.security_values import _seal_refuses

from edges.security_world import _who
from promptpotter.application.account import put_account_key, remove_account_key
from promptpotter.config.paths import short_form
from promptpotter.config.settings import desk_key_file, settings
from promptpotter.infrastructure.identity import sealing
from promptpotter.infrastructure.store.io import write_bytes, write_json


def test_a_held_key_opens_only_in_its_own_slot_account_and_whole_file_under_a_32_byte_key() -> None:
    # Read as keys, each of these bills a key its account never held, or a stranger's.
    owner, other = workspace(_who("owner-1")), workspace(_who("other-1"))
    for stores in (owner, other):
        put_account_key(stores, "openai", SecretStr("sk-openai-0123456789"))
        put_account_key(stores, "groq", SecretStr("sk-groq-0123456789ab"))
    held, theirs = owner.api_keys.path.read_bytes(), other.api_keys.path.read_bytes()
    assert b"sk-openai" not in held, "a held key rests in clear"
    doc = json.loads(held)
    keys, seal = doc["keys"], doc["keys"]["openai"]["sealed"]
    flipped = {**keys, "openai": {**keys["openai"], "sealed": seal[:30] + "A_"[seal[30] == "A"] + seal[31:]}}
    slots = {"openai": keys["groq"], "groq": keys["openai"]}
    attacks = {
        "a flipped byte": (owner, {**doc, "keys": flipped}),
        "a slot swap": (owner, {**doc, "keys": slots}),
        "a dropped entry": (owner, {**doc, "keys": {"openai": keys["openai"]}}),
        "an account swap": (other, doc),
    }
    for attack, (victim, planted) in attacks.items():
        write_json(victim.api_keys.path, planted)
        assert _seal_refuses(victim.api_keys.load), f"{attack} opened"
        write_bytes(owner.api_keys.path, held)
        write_bytes(other.api_keys.path, theirs)
    assert owner.api_keys.load()["openai"].secret.get_secret_value() == "sk-openai-0123456789"
    write_bytes(owner.api_keys.box_key, owner.api_keys.box_key.read_bytes()[:31])
    assert _seal_refuses(owner.api_keys.load), "a 31-byte box key opened"
    for door in (lambda: sealing.seal(b"", "sk", bound=("t",)), lambda: sealing.unseal(b"k" * 31, seal, bound=("t",))):
        assert _seal_refuses(door), "a key not 32 bytes sealed or opened"


def test_a_lost_box_key_is_never_replaced_while_a_seal_waits_and_an_account_can_drop_its_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A key made anew would leave every account sealed under the lost one; one read as "no keys"
    # would bill the host's for the account's sends.
    owner, newcomer = workspace(_who("owner-1")), workspace(_who("new-1"))
    put_account_key(owner, "openai", SecretStr("sk-openai-0123456789"))
    owner.api_keys.box_key.unlink()
    assert _seal_refuses(owner.api_keys.load), "a key no box key opens read as none held"
    assert _seal_refuses(lambda: put_account_key(newcomer, "groq", SecretStr("sk-groq-0123456789ab")))
    assert not owner.api_keys.box_key.exists(), "a lost box key was replaced"
    # Refused `api_key_not_held` where it dropped none: the account can drop a key it lost.
    assert remove_account_key(owner, "openai").provider == "openai"
    put_account_key(newcomer, "groq", SecretStr("sk-groq-0123456789ab"))
    assert newcomer.api_keys.load()["groq"].secret.get_secret_value() == "sk-groq-0123456789ab"
    monkeypatch.setattr(settings, "BOX_KEY_FILE", str(fact_root().home / "identity" / "box.key"))
    assert _seal_refuses(newcomer.api_keys.load), "a box key inside the data root was read"


def test_an_install_naming_no_box_key_file_seals_under_the_desk_key_read_once() -> None:
    # A key looked for where the environment points NOW finds none, and the landing makes a second.
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(settings, "BOX_KEY_FILE", "")
        elsewhere = Path(__file__).parent
        desk = sealing.key_path(elsewhere)
        assert desk == Path(short_form(desk_key_file().resolve()))
        for name in ("APPDATA", "XDG_CONFIG_HOME"):
            mp.setenv(name, str(elsewhere / "moved"))
        assert sealing.key_path(elsewhere) == desk, "the desk key moved with the environment"
