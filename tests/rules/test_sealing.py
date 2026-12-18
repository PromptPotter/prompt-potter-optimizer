"""The seal's format, pinned by a known answer, and the desk key's file, off the OS's per-user
directory or the one a unit names (`promptpotter/infrastructure/identity/sealing.py`, `promptpotter/config/paths.py::os_user_dir`)."""

import functools
import importlib.util
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import pytest

from promptpotter.config import settings as settings_module
from promptpotter.config.paths import NoUserDirectoryError, os_user_dir, short_form
from promptpotter.config.settings import desk_key_file, settings
from promptpotter.infrastructure.identity import sealing
from rules.security_values import _seal_refuses


def test_the_seal_format_is_pinned_by_a_known_answer() -> None:
    # A format drift would read every box's sealed keys as tampered.
    key, bound = bytes(range(32)), ("acct", "groq", "2026-11-27T00:00:00Z")
    vector = "AYUB7SdNPU27hS45judFYdLA4unXoDlwgVDHphK79f3ZqBTbJcNoqOK0kgzak51tmihq6JYA6knUrg7rEltlraJBjp_GpFU4"
    assert sealing.unseal(key, vector, bound=bound) == "sk-known-answer"
    for moved in (("other", *bound[1:]), (bound[0], "openai", bound[2]), (*bound[:2], "2026")):
        opened = functools.partial(sealing.unseal, key, vector, bound=moved)
        assert _seal_refuses(opened), f"opened as {moved}"
    assert _seal_refuses(lambda: sealing.unseal(bytes(32), vector, bound=bound)), "another key"
    assert sealing.file_tag(key, ["acct", "groq"]) == "IA6OqGvg7TIevXcAziMngupVEhz_DLzd335BRP1laNM="


def test_os_user_dir_answers_each_platforms_data_and_config_directory() -> None:
    # A home or key looked for in a directory other than the one it was made in is read as none held.
    user, named = Path("/u"), Path("/named")
    rows: list[tuple[str, Literal["data", "config"], dict[str, Path], Path]] = [
        ("win32", "data", {}, user / "AppData" / "Local" / "PromptPotter"),
        ("win32", "config", {}, user / "AppData" / "Roaming" / "PromptPotter"),
        ("win32", "data", {"LOCALAPPDATA": named}, named / "PromptPotter"),
        ("win32", "config", {"APPDATA": named}, named / "PromptPotter"),
        ("darwin", "data", {}, user / "Library" / "Application Support" / "PromptPotter"),
        ("darwin", "config", {}, user / "Library" / "Preferences" / "PromptPotter"),
        ("linux", "data", {}, user / ".local" / "share" / "promptpotter"),
        ("linux", "config", {}, user / ".config" / "promptpotter"),
        ("linux", "data", {"XDG_DATA_HOME": named}, named / "promptpotter"),
        ("linux", "config", {"XDG_CONFIG_HOME": named}, named / "promptpotter"),
    ]
    for platform, purpose, env, expected in rows:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "platform", platform)
            mp.setattr(Path, "home", lambda: user)
            for name in ("XDG_DATA_HOME", "XDG_CONFIG_HOME", "LOCALAPPDATA", "APPDATA"):
                mp.delenv(name, raising=False)
            for name, value in env.items():
                mp.setenv(name, str(value))
            assert os_user_dir(purpose) == expected, (platform, purpose, env)


@contextmanager
def _homeless() -> Iterator[pytest.MonkeyPatch]:
    # A unit's environment may name no home, and its user hold none: `Path.home` then raises.
    def none() -> Path:
        raise RuntimeError("Could not determine home directory.")

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(Path, "home", none)
        for name in ("HOME", "USERPROFILE", "APPDATA", "XDG_CONFIG_HOME"):
            mp.delenv(name, raising=False)
        desk_key_file.cache_clear()
        yield mp
    desk_key_file.cache_clear()


def test_a_unit_with_no_home_imports_settings_and_reads_the_box_key_it_names() -> None:
    # An import or a key read that raised would leave the box down for want of a directory it never uses.
    with _homeless() as mp:
        spec = importlib.util.spec_from_file_location("homeless_settings", settings_module.__file__)
        assert spec is not None and spec.loader is not None
        spec.loader.exec_module(importlib.util.module_from_spec(spec))
        named = Path(__file__).with_name("box.key")
        mp.setattr(settings, "BOX_KEY_FILE", str(named))
        assert sealing.key_path(Path(__file__).parent.parent / "edges") == Path(short_form(named.resolve()))


def test_a_desk_key_under_no_home_and_no_override_refuses_by_name() -> None:
    # A bare `RuntimeError` mid-request reads as a crash, not as the BOX_KEY_FILE an operator sets.
    with _homeless() as mp:
        mp.setattr(settings, "BOX_KEY_FILE", "")
        with pytest.raises(NoUserDirectoryError):
            sealing.key_path(Path(__file__).parent)
