import re
from typing import Annotated

from pydantic import AfterValidator, Field

from promptpotter.domain.cycle_paths import ID_COMPONENT_RE

_DATASET_NAME = r"[a-z0-9][a-z0-9_-]*(/[a-z0-9][a-z0-9_-]*)*"
_DATASET_NAME_RE = re.compile(_DATASET_NAME)


def validate_dataset_name(name: str) -> str:
    """The name IS the dataset's path under its tier, ``/``-separated; lowercase-only, since both
    shipped filesystems fold case."""
    if not _DATASET_NAME_RE.fullmatch(name) or not all(
        ID_COMPONENT_RE.fullmatch(segment) for segment in name.split("/")
    ):
        raise ValueError(
            f"Invalid dataset name: {name!r}. `/`-separated segments of lowercase alphanumerics, hyphens and "
            "underscores, each starting with a letter or digit and none a Windows device name (con, nul, com1, ...)."
        )
    return name


# Parsed where the payload parses: a malformed name is the caller's 422, never a store's 500. Its schema states the
# grammar, so one that moves moves the landing key; the check adds the device names, which no schema's pattern can say.
DatasetName = Annotated[
    str, Field(json_schema_extra={"pattern": f"^{_DATASET_NAME}$"}), AfterValidator(validate_dataset_name)
]
