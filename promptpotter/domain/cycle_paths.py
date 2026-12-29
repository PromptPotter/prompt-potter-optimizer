"""A cycle's address is a ``CyclePath``, never an id: ids repeat across sibling inner trees (``.inner``)."""

import os
import re
from pathlib import Path, PurePosixPath
from typing import Annotated, Literal, NamedTuple, NewType, get_args

from pydantic import AfterValidator, Field
from pydantic.fields import FieldInfo

from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import BadRequestError

CycleDir = NewType("CycleDir", Path)
WorkspaceDir = NewType("WorkspaceDir", Path)

HOP_SEP = "~"
# The two workspaces under the data root: an account's (`projects/<tenant>`), and an L4 inner tree's
# (`.inner/<owner path>/<tenant>`), flat, each named by its owner's path: nested in its cycle, one exceeds MAX_PATH.
PROJECTS_DIR = "projects"
INNER_TREES_DIR = ".inner"
UNIT_SEP = "::"
# An id's charset, as a schema states it: a schema's pattern takes no lookahead.
_ID = r"[a-zA-Z0-9_.-]*[a-zA-Z0-9_-]"
# Fullmatched, case-folded; no escapes, so the browser's is byte-identical. A trailing dot (so every
# all-dots traversal segment) and a Windows device name each open another file than the one spelled.
ID_COMPONENT_PATTERN = rf"(?!(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?![a-zA-Z0-9_-])){_ID}"

ID_COMPONENT_RE = re.compile(ID_COMPONENT_PATTERN, re.IGNORECASE)


def validate_path_component(name: str) -> str:
    if not ID_COMPONENT_RE.fullmatch(name):
        raise ValueError(
            f"Invalid path component: {name!r}. Only alphanumerics, hyphens, underscores and "
            "dots, never ending on a dot, and no Windows device name (CON, NUL, COM1, ...)."
        )
    return name


# Admit `~` or `:` into the charset and a deep path splits into a DIFFERENT well-formed address.
if any(ID_COMPONENT_RE.fullmatch(ch) for ch in HOP_SEP + UNIT_SEP):
    raise RuntimeError(
        f"cycle-path grammar is not round-trippable: a separator in {HOP_SEP + UNIT_SEP!r} matches the id charset "
        f"{ID_COMPONENT_PATTERN!r}, so encode/decode would silently resolve one address as another."
    )


class CycleHop(FrozenModel):
    """One ``(campaign, cycle)`` step of a cycle path; neither id names a cycle alone."""

    campaign_id: str
    cycle_id: str

    @property
    def address(self) -> str:
        """Its hierarchy address in the tree that holds it, as every cycle read and command takes one."""
        return encode_cycle_path((self,))


CyclePath = tuple[CycleHop, ...]
# An individual's content id; a proposal rejected before it cost a cell is keyed by its slot.
ArmKey = NewType("ArmKey", str)


def encode_cycle_path(path: CyclePath) -> str:
    """A cycle's address, its hops joined; the webapp's encoder is the SAME codec."""
    return HOP_SEP.join(f"{hop.campaign_id}{UNIT_SEP}{hop.cycle_id}" for hop in path)


def decode_cycle_path(encoded: str | None) -> CyclePath:
    """Absent decodes to ``()`` (no hop); component VALIDATION is ``inner_tree``'s."""
    if not encoded:
        return ()
    hops: list[CycleHop] = []
    for seg in encoded.split(HOP_SEP):
        campaign, sep, cycle = seg.partition(UNIT_SEP)
        if not sep or not campaign or not cycle:
            raise BadRequestError(f"Malformed cycle-path hop: {seg!r} (expected 'campaign{UNIT_SEP}cycle').")
        hops.append(CycleHop(campaign_id=campaign, cycle_id=cycle))
    return tuple(hops)


# A subject's mask: the lens it is graded under and the samples it is restricted to.
LensKind = Literal["evaluator", "abort"]
_LENS_KINDS: dict[str, LensKind] = {kind: kind for kind in get_args(LensKind)}


class Lens(NamedTuple):
    kind: LensKind
    body: str

    @property
    def spelling(self) -> str:
        return f"{self.kind}:{self.body}"


def parse_lens(value: str, *, allow_abort: bool) -> Lens:
    """A comparable LEVEL refuses ``abort:``: a gate switched off changes which candidates ran, not a score."""
    name, sep, body = value.partition(":")
    kind = _LENS_KINDS.get(name) if sep else None
    if kind is None or (kind == "abort" and not allow_abort):
        expected = (
            "'evaluator:<part>=<expression>' or 'abort:<variant>'"
            if allow_abort
            else "'evaluator:<part>=<expression>'; an abort lens is a lineage-tree question, not a comparable level"
        )
        raise BadRequestError(f"Unknown lens: {value!r} (expected {expected})")
    if kind == "evaluator" and not all(lens_part(body)):
        raise BadRequestError(f"Lens {value!r} names no part: expected 'evaluator:<part>=<expression>'")
    return Lens(kind, body)


def lens_part(body: str) -> tuple[str, str]:
    """An ``evaluator:`` lens body as the part it names and the expression it lays there."""
    name, _, expression = body.partition("=")
    return name.strip(), expression.strip()


def parse_sample_ids(text: str | None) -> frozenset[int] | None:
    if not text or not text.strip():
        return None
    try:
        ids = frozenset(int(tok) for tok in text.split(",") if tok.strip())
    except ValueError as exc:
        raise BadRequestError(f"Invalid samples list: {text!r} ({exc})") from exc
    return ids or None


SubjectKind = Literal["campaign", "cycle", "candidate"]


def parse_pool(spec: str) -> tuple[str, CyclePath]:
    """``[<chain>~]<name>``: a dataset, in the inner-tree chain it is read in."""
    above, _, name = spec.rpartition(HOP_SEP)
    if not name:
        raise BadRequestError(f"Address {spec!r} names no dataset.")
    return name, decode_cycle_path(above)


class Subject(NamedTuple):
    """One address of the record: a campaign, or a cycle and what in it (a round, a candidate,
    a line of its ledger, ``at``), in the L4 inner-tree chain it is read in (``inside``), under the
    mask it is read through (``lens``, ``samples``).

    One spelling on every wire, read back here: the hierarchy address (`parse_address` / `address`),
    which an evidence read alone may follow with its mask (`parse` / `key`).
    """

    campaign_id: str
    cycle_id: str = ""
    candidate_id: str = ""
    inside: CyclePath = ()
    lens: Lens | None = None
    samples: frozenset[int] | None = None
    round: int | None = None
    at: int | None = None

    @classmethod
    def of(cls, path: CyclePath) -> Subject:
        """The cycle at the end of *path*, in the chain above it."""
        *inside, hop = path
        return cls(hop.campaign_id, hop.cycle_id, inside=tuple(inside))

    @property
    def kind(self) -> SubjectKind:
        if self.candidate_id:
            return "candidate"
        return "cycle" if self.cycle_id else "campaign"

    @property
    def path(self) -> CyclePath:
        """The chain down to the cycle; a campaign subject names no cycle, so it has none."""
        if not self.cycle_id:
            raise BadRequestError(f"Campaign {self.campaign_id!r} names no cycle; address a cycle.")
        return (*self.inside, CycleHop(campaign_id=self.campaign_id, cycle_id=self.cycle_id))

    @property
    def root_campaign_id(self) -> str:
        """The top-level campaign the address sits under: whose tenant tree reads it."""
        return self.inside[0].campaign_id if self.inside else self.campaign_id

    @classmethod
    def parse(cls, spec: str) -> Subject:
        """``<address>[;lens=…][;samples=1,2,3]``, the address a campaign's, a cycle's or a candidate's."""
        # `;` cannot appear in a safe-AST formula, so a lens needs no escaping.
        address, *segments = spec.split(";")
        subject = cls.parse_address(address)
        if subject.at is not None or (subject.round is not None and not subject.candidate_id):
            raise BadRequestError(f"Subject {spec!r} names a step; address the campaign, the cycle or a candidate.")
        for segment in segments:
            name, _, value = segment.partition("=")
            if name == "lens":
                subject = subject._replace(lens=parse_lens(value, allow_abort=False))
            elif name == "samples":
                subject = subject._replace(samples=parse_sample_ids(value))
            else:
                raise BadRequestError(f"Unknown segment {segment!r} on {spec!r} (expected lens= or samples=).")
        if subject.lens and subject.kind != "cycle":
            raise BadRequestError(
                f"A {subject.kind} takes no lens: an alternative formula re-decides ELECTIONS, "
                "and only a cycle has any. Address the branch instead."
            )
        return subject

    @property
    def key(self) -> str:
        """Its address and its mask, which `parse` reads back."""
        mask = [f"lens={self.lens.spelling}"] if self.lens else []
        if self.samples:
            mask.append("samples=" + ",".join(str(s) for s in sorted(self.samples)))
        return ";".join([self.address, *mask])

    @classmethod
    def parse_address(cls, address: str) -> Subject:
        """A hierarchy address: ``[<chain>~]<campaign>``, or a cycle's path then
        ``/r<round>[/<candidate>]`` or ``/@<offset>``."""
        head, slash, rest = address.partition("/")
        *above, last = head.split(HOP_SEP)
        inside = decode_cycle_path(HOP_SEP.join(above))
        campaign_id, sep, cycle_id = last.partition(UNIT_SEP)
        if not all(map(ID_COMPONENT_RE.fullmatch, (campaign_id, cycle_id) if sep else (campaign_id,))) or (
            slash and not sep
        ):
            raise BadRequestError(f"Malformed address: {address!r}.")
        subject = cls(campaign_id, cycle_id, inside=inside)
        if not slash:
            return subject
        step, _, candidate = rest.partition("/")
        try:
            if step.startswith("@") and not candidate:
                return subject._replace(at=int(step[1:]))
            if step.startswith("r"):
                return subject._replace(round=int(step[1:]), candidate_id=candidate)
        except ValueError:
            pass
        raise BadRequestError(f"Malformed address: {address!r}.")

    @property
    def address(self) -> str:
        """Its hierarchy address, which `parse_address` reads back."""
        if not self.cycle_id:
            above = (encode_cycle_path(self.inside),) if self.inside else ()
            return HOP_SEP.join((*above, self.campaign_id))
        cycle = encode_cycle_path(self.path)
        if self.at is not None:
            return f"{cycle}/@{self.at}"
        if self.round is None:
            if self.candidate_id:
                raise ValueError(f"candidate {self.candidate_id!r} names no round to address")
            return cycle
        stepped = f"{cycle}/r{self.round}"
        return f"{stepped}/{self.candidate_id}" if self.candidate_id else stepped


_HOP = f"{_ID}{UNIT_SEP}{_ID}"


def _address(pattern: str, said: str) -> tuple[FieldInfo, AfterValidator]:
    """An address a command files: the one *pattern* its schema states and its check holds it to, so a grammar that
    moves moves the landing key, and a refusal in words."""

    def check(address: str) -> str:
        if not re.fullmatch(pattern, address):
            raise ValueError(f"{address!r} is no address of {said}.")
        try:
            Subject.parse_address(address)
        except BadRequestError as exc:
            raise ValueError(exc.message) from exc
        return address

    return Field(json_schema_extra={"pattern": f"^{pattern}$"}), AfterValidator(check)


# A cycle on every wire, and what a root starts from: a hierarchy address `Subject.parse_address` reads back.
CYCLE_ADDRESS_CHARS = 1024
CycleAddress = Annotated[str, *_address(f"({_HOP}{HOP_SEP})*{_HOP}", "a cycle: `campaign::cycle` and no step")]
_ROOT = f"({_HOP}{HOP_SEP})*{_ID}({UNIT_SEP}{_ID}(/r[0-9]+/.+)?)?"
RootAddress = Annotated[str, *_address(_ROOT, "a campaign, its root cycle or a candidate: `…/r<round>/<candidate>`")]


def parent_address(cycle_dir: Path, parent_dir: Path) -> str:
    """What a mint record names its parent by: a path, so a cycle in another tree is one too."""
    return PurePosixPath(*Path(os.path.relpath(parent_dir, cycle_dir)).parts).as_posix()


def sibling_cycle_id(parent: str | None) -> str | None:
    """The parent's cycle id where it is a sibling in the same campaign; ``None`` for a root or a cycle cut from another tree."""
    if parent is None:
        return None
    parts = PurePosixPath(parent).parts
    return parts[1] if len(parts) == 2 and parts[0] == ".." else None
