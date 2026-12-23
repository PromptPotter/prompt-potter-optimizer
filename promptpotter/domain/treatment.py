from promptpotter.domain.strict_model import FrozenModel, filed_dump
from promptpotter.shared.hashing import stable_hash


class Treatment(FrozenModel):
    """Two runs are one treatment only where ``digest`` agrees; no measurement key reads it."""

    optimizer: str
    version: str
    # Per llm node; a resume diverges on these.
    prompt_hashes: dict[str, str]
    # The roster, each row's kind, member and member data, the walks, and each walked member's resolved knobs
    # (`ManifestSelection.manifest_values`): a knob off its code default, a walk or a roster edit is a new
    # treatment, a stated default none; a row's call settings, levers and prompt are `prompt_hashes`'s.
    manifest: str
    # Its behaviour key (`optimizer_manifest.py::behaviour_key`) beside its initializers' material.
    behaviour: str

    @property
    def digest(self) -> str:
        return stable_hash(filed_dump(self))
