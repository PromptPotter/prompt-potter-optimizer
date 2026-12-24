import json
import urllib.request
from collections.abc import Iterable
from typing import Any

from promptpotter.domain.dataset_source import Source, SourceKind
from promptpotter.shared.extras import Extra, require_extra


def from_hub(src: Source, names: Iterable[str] = ()) -> list[dict[str, Any]]:
    """*src*'s hub `split` at its pinned ``rev`` (in its `config` and `data_files` where it names them),
    each class-label column of *names* read as its label's name."""
    require_extra(Extra.BENCHMARKS)
    from datasets import load_dataset

    files = {"data_files": src["data_files"]} if "data_files" in src.params else {}
    split = load_dataset(src.repo, *src.configs, revision=src.rev, split=src["split"], **files)
    decoders = {name: named for name in names if (named := getattr(split.features[name], "int2str", None))}
    return [{**row, **{name: decode(row[name]) for name, decode in decoders.items()}} for row in split]


def source_file(src: Source, path: str) -> str:
    """One file of *src*'s repo at its pinned ``rev``, verbatim, from the hub or GitHub."""
    url = (
        f"https://huggingface.co/datasets/{src.repo}/resolve/{src.rev}/{path}"
        if src.kind is SourceKind.HUB
        else f"https://raw.githubusercontent.com/{src.repo}/{src.rev}/{path}"
    )
    with urllib.request.urlopen(url, timeout=60) as response:
        return str(response.read().decode("utf-8"))


def source_extra(src: Source | None) -> Extra | None:
    """What a fetch of *src* imports: the hub split's reader's (`from_hub`), never a `path`'s, read raw."""
    split = src is not None and src.kind is SourceKind.HUB and "path" not in src.params
    return Extra.BENCHMARKS if split else None


def source_rows(src: Source, names: Iterable[str] = ()) -> list[dict[str, Any]]:
    """*src*'s rows: its `path`, a JSONL file read raw, since a row's nested fields may share no
    schema an Arrow table holds, split on ``\n`` alone (a row's text may hold a U+2028); else its hub
    split (`from_hub`)."""
    if "path" in src.params:
        return [json.loads(line) for line in source_file(src, str(src["path"])).split("\n") if line.strip()]
    return from_hub(src, names)
