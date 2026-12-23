"""A cycle's address is a ``CyclePath``, never an id: ids repeat across sibling inner trees (``.inner``)."""

import os
import re
from pathlib import Path, PurePosixPath
from typing import Annotated, Literal, NamedTuple, NewType, get_args

from pydantic import AfterValidator

from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import BadRequestError

CycleDir = NewType("CycleDir", Path)
WorkspaceDir = NewType("WorkspaceDir", Path)

# One author for both languages: `scripts/build_ts_types.py::_emit_cycle_path_grammar` emits all three.
HOP_SEP = "~"
# The two workspaces under the data root: an account's (`projects/<tenant>`), and an L4 inner tree's
# (`.inner/<owner path>/<tenant>`), flat, each named by its owner's path: nested in its cycle, one exceeds MAX_PATH.
PROJECTS_DIR = "projects"
INNER_TREES_DIR = ".inner"
UNIT_SEP = "::"
# Fullmatched, case-folded; no escapes, so the browser's is byte-identical. A trailing dot (so every
# all-dots traversal segment) and a Windows device name each open another file than the one spelled.
ID_COMPONENT_PATTERN = r"(?!(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?![a-zA-Z0-9_-]))[a-zA-Z0-9_.-]*[a-zA-Z0-9_-]"

ID_COMPONENT_RE = re.compile(ID_COMPONENT_PATTERN, re.IGNORECASE)


def validate_path_component(name: str) -> str:
    if not ID_COMPONENT_RE.fullmatch(name):
        raise ValueError(
            f"Invalid path component: {name!r}. Only alphanumerics, hyphens, underscores and "
            "dots, never ending on a dot, and no Windows device name (CON, NUL, COM1, ...)."
        )
    return name


# An id one path segment holds, read on the ids' own grammar: a family campaign id holds a dot.
PathComponent = Annotated[str, AfterValidator(validate_path_component)]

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


CyclePath = tuple[CycleHop, ...]


def encode_cycle_path(path: CyclePath) -> str:
    """The SAME codec as the wire's ``descend`` tail and the webapp's encoder."""
    return HOP_SEP.join(f"{hop.campaign_id}{UNIT_SEP}{hop.cycle_id}" for hop in path)


def decode_cycle_path(encoded: str | None) -> CyclePath:
    """Absent decodes to ``()`` (no hops below the root); component VALIDATION is ``inner_tree``'s."""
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
# How many `/`-joined parts each kind's evidence spelling takes (a candidate's: `…/r<round>/<arm>`).
SUBJECT_ARITY: dict[SubjectKind, int] = {"campaign": 1, "cycle": 2, "candidate": 4}

_POOL_SEGMENTS = frozenset({"in"})
_SUBJECT_SEGMENTS = _POOL_SEGMENTS | {"lens", "samples"}


def _segments(
    spec: str, segments: list[str], *, allowed: frozenset[str]
) -> tuple[CyclePath, Lens | None, frozenset[int] | None]:
    """The ``;name=value`` segments after an address: its inner-tree chain, then its mask."""
    inside: CyclePath = ()
    lens: Lens | None = None
    samples: frozenset[int] | None = None
    for segment in segments:
        name, _, value = segment.partition("=")
        if name not in allowed:
            raise BadRequestError(
                f"Unknown segment {segment!r} on {spec!r} (expected {', '.join(f'{a}=' for a in sorted(allowed))})."
            )
        if name == "in":
            inside = decode_cycle_path(value)
        elif name == "lens":
            lens = parse_lens(value, allow_abort=False)
        else:
            samples = parse_sample_ids(value)
    return inside, lens, samples


def parse_pool(spec: str) -> tuple[str, CyclePath]:
    """``<name>[;in=<c::y~…>]``: a dataset or campaign name, in the inner-tree chain it is read in."""
    name, *segments = spec.split(";")
    if not name:
        raise BadRequestError(f"Address {spec!r} names nothing before its segments.")
    return name, _segments(spec, segments, allowed=_POOL_SEGMENTS)[0]


class Subject(NamedTuple):
    """One address of the record: a campaign, or a cycle and what in it (a round, a candidate,
    a line of its ledger, ``at``), in the L4 inner-tree chain it is read in (``inside``), under the
    mask it is read through (``lens``, ``samples``).

    Every wire spelling of an address is one of its encodings, each read back here: the evidence
    subject string (`parse` / `key`), the hierarchy address (`parse_address` / `address`), which a
    cycle read takes, and a cycle command's ``descend`` tail (`below` / `descend`).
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

    @classmethod
    def below(cls, campaign_id: str, cycle_id: str, descend: str | None) -> Subject:
        """A per-cycle address: the root hop, then the ``descend`` tail of hops below it."""
        root = CycleHop(campaign_id=campaign_id, cycle_id=cycle_id)
        return cls.of((root, *decode_cycle_path(descend)))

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

    @property
    def descend(self) -> str | None:
        """The ``descend`` tail: every hop below the root's, unset where there is none."""
        return encode_cycle_path(self.path[1:]) or None

    @property
    def command_fields(self) -> dict[str, str]:
        """A cycle command's address fields: the root hop and the tail below it."""
        root = self.path[0]
        fields = {"campaign_id": root.campaign_id, "cycle_id": root.cycle_id}
        if (descend := self.descend) is not None:
            fields["descend"] = descend
        return fields

    @classmethod
    def parse(cls, spec: str) -> Subject:
        """``kind:<campaign>[/<cycle>[/r<round>/<candidate>]][;in=<c::y~…>][;lens=…][;samples=1,2,3]``."""
        # `;` cannot appear in a safe-AST formula, so a lens needs no escaping.
        address, *segments = spec.split(";")
        kind, sep, rest = address.partition(":")
        arity = SUBJECT_ARITY.get(kind)  # type: ignore[call-overload]
        if not sep or arity is None:
            raise BadRequestError(
                f"Unknown subject kind in {spec!r} (expected one of {sorted(SUBJECT_ARITY)}, "
                "as `kind:<campaign>[/<cycle>[/r<round>/<candidate>]]`)."
            )
        parts = rest.split("/")
        if len(parts) != arity or not all(parts):
            raise BadRequestError(
                f"Subject {spec!r} addresses {len([p for p in parts if p])} id(s); a "
                f"{kind!r} subject takes exactly {arity}."
            )
        inside, lens, samples = _segments(spec, segments, allowed=_SUBJECT_SEGMENTS)
        if lens and kind != "cycle":
            raise BadRequestError(
                f"A {kind!r} subject takes no lens: an alternative formula re-decides ELECTIONS, "
                "and only a cycle has any. Address the branch instead."
            )
        ids = [*parts, ""]
        subject = cls(ids[0], ids[1], inside=inside, lens=lens, samples=samples)
        if kind != "candidate":
            return subject
        # Its `r<round>/<arm>` tail is the hierarchy address's, read by that address's parser.
        tail = "/".join(parts[2:])
        return cls.parse_address(f"{subject.address}/{tail}")._replace(samples=samples)

    @property
    def key(self) -> str:
        """Its evidence spelling, which `parse` reads back."""
        step = f"r{self.round}" if self.candidate_id else ""
        ids = [p for p in (self.campaign_id, self.cycle_id, step, self.candidate_id) if p]
        segments = [f"in={encode_cycle_path(self.inside)}"] if self.inside else []
        if self.lens:
            segments.append(f"lens={self.lens.spelling}")
        if self.samples:
            segments.append("samples=" + ",".join(str(s) for s in sorted(self.samples)))
        return ";".join([f"{self.kind}:{'/'.join(ids)}", *segments])

    @classmethod
    def parse_address(cls, address: str) -> Subject:
        """A hierarchy address: ``[<chain>~]<campaign>``, or a cycle's path then
        ``/r<round>[/<candidate>]`` or ``/@<offset>``."""
        head, slash, rest = address.partition("/")
        *above, last = head.split(HOP_SEP)
        inside = decode_cycle_path(HOP_SEP.join(above))
        campaign_id, sep, cycle_id = last.partition(UNIT_SEP)
        if not campaign_id or (sep and not cycle_id) or (slash and not sep):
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


def _names_a_cycle(address: str) -> str:
    try:
        path = Subject.parse_address(address).path
    except BadRequestError as exc:
        raise ValueError(exc.message) from exc
    if encode_cycle_path(path) != address:
        raise ValueError(f"{address!r} names a step in a cycle; address the cycle.")
    return address


# A cycle on every wire: its hierarchy address, whole, which `Subject.parse_address` reads back.
CycleAddress = Annotated[str, AfterValidator(_names_a_cycle)]


def parent_address(cycle_dir: Path, parent_dir: Path) -> str:
    """What a mint record names its parent by: a path, so a cycle in another tree is one too."""
    return PurePosixPath(*Path(os.path.relpath(parent_dir, cycle_dir)).parts).as_posix()


def sibling_cycle_id(parent: str | None) -> str | None:
    """The parent's cycle id where it is a sibling in the same campaign; ``None`` for a root or a cycle cut from another tree."""
    if parent is None:
        return None
    parts = PurePosixPath(parent).parts
    return parts[1] if len(parts) == 2 and parts[0] == ".." else None
