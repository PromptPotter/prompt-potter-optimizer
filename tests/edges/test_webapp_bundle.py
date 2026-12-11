"""A checkout's built page reads broken once its tree moves (`promptpotter/application/webapp_bundle.py`)."""

import json
import subprocess
from pathlib import Path

import pytest

from promptpotter.application import webapp_bundle

pytestmark = pytest.mark.usefixtures("served_home")


def test_a_first_file_in_a_directory_made_after_a_load_breaks_the_kept_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A directory no listed file sits in went unstatted, so its first file left "held" on a moved tree.
    def git(*argv: str) -> str:
        return subprocess.run(["git", *argv], cwd=tmp_path, check=True, capture_output=True, text=True).stdout

    git("init", "-q")
    (tmp_path / ".gitignore").write_text("webapp/out/\n", encoding="utf-8")
    (tmp_path / "webapp" / "out").mkdir(parents=True)
    (tmp_path / "webapp" / "main.ts").write_text("export {};\n", encoding="utf-8")
    git("add", "-A")
    tree = git("write-tree", "--prefix=webapp/").strip()
    stamp = tmp_path / "webapp" / "out" / webapp_bundle.BUILD_SOURCE
    stamp.write_text(json.dumps({"webapp_tree": tree}), encoding="utf-8")
    monkeypatch.setattr(webapp_bundle, "source_checkout_root", lambda: tmp_path)
    monkeypatch.setattr(webapp_bundle, "webapp_static_root", lambda: tmp_path / "webapp" / "out")
    monkeypatch.setattr(webapp_bundle, "_kept", {})

    assert (said := webapp_bundle.webapp_bundle()) is not None and said.state == "held", said
    (tmp_path / "webapp" / "x").mkdir()
    assert (said := webapp_bundle.webapp_bundle()) is not None and said.state == "held", said
    (tmp_path / "webapp" / "x" / "first.ts").write_text("export {};\n", encoding="utf-8")
    assert (said := webapp_bundle.webapp_bundle()) is not None and said.state == "broken", said
