from promptpotter.domain.strict_model import FrozenModel, filed_dump
from promptpotter.shared.hashing import stable_hash


class Treatment(FrozenModel):
    """Two runs are one treatment only where ``digest`` agrees; no measurement key reads it."""

    optimizer: str
    version: str
    # Per llm node; a resume diverges on these.
    prompt_hashes: dict[str, str]
    # The roster, each row's kind, member and member data, the walks, and each walked member's resolved
    # knobs, code defaults in (`ManifestSelection.manifest_values`): a knob, a walk, a roster edit or a
    # moved member default is a new treatment; a row's call settings, levers and prompt are `prompt_hashes`'s.
    manifest: str
    # Its behaviour key (`optimizer_manifest.py::behaviour_key`) beside its initializers' material.
    behaviour: str

    @property
    def digest(self) -> str:
        return stable_hash(filed_dump(self))
