import datetime
from typing import Annotated, Literal

from pydantic import Field

from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.opt_search_point import CarriesSnippetVersions
from promptpotter.domain.prompt_block import Authored, BlockPack, Cited, Presumption, PromptPart, Snippet, snippet_id
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.account_packs import bank_into_account_pack
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import NotFoundError, OperatorInputError
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.worded import Worded

# What a library surface filters its snippets by, beside the part they suit.
type SnippetFacet = Literal["source", "method", "pack", "tag"]

SNIPPET_FACET_WORDS: Worded[SnippetFacet, str] = Worded(
    {"source": "Source", "method": "Method", "pack": "Pack", "tag": "Tags"}
)


class LibrarySource(StrictModel):
    """One cited work a snippet names, as its pack declares it; an authored snippet names none."""

    id: str = Field(description="The work's arXiv id, a cited snippet's `source`")
    title: str
    short_title: str = Field(description="The title up to its first colon, for a chip")
    first_author: str
    year: int


class LibraryCited(StrictModel):
    """A snippet its pack cites from a published work."""

    kind: Literal["cited"]
    source: str = Field(description="The work's arXiv id, a `sources` id")
    method: str = Field(description="The cited technique's family as its pack records it")


class LibraryAuthored(StrictModel):
    """A snippet an account wrote: a version of the one it was edited from, or written from nothing."""

    kind: Literal["authored"]
    author: str
    version: int = Field(ge=1, description="One past the snippet it supersedes, a cited one counting 0")
    supersedes: str | None = Field(description="The `id` of the snippet it was edited from; null for a new one")


class LibrarySnippet(StrictModel):
    """One snippet of one pack the account reads, as a library surface lists it."""

    id: str = Field(description="Its content id, the suffix of each pool entry `{part}.{id}` it expands into")
    text: str
    suits: list[PromptPart] = Field(description="The prompt parts it suits, in `PROMPT_FIELDS` order")
    presumes: list[Presumption] = Field(description="What it takes for granted of the run it lands in")
    tags: list[str] = Field(description="Free labels for search alone; nothing else reads them")
    pack: str = Field(description="The pack holding it, as a `packs` knob names it")
    provenance: Annotated[LibraryCited | LibraryAuthored, Field(discriminator="kind")]
    lineage_source: str = Field(description="The `source` its lineage's first snippet cites, else `authored`")


class LibraryResponse(StrictModel):
    """Every snippet the account reads: the install's packs beside its own, for target and optimizer prompts alike."""

    parts: list[PromptPart] = Field(description="The closed set `suits` draws from, in `PROMPT_FIELDS` order")
    sources: list[LibrarySource] = Field(description="Every work a cited snippet names, once, in first-named order")
    snippets: list[LibrarySnippet] = Field(description="The install's packs by name, then the account's")
    refused: list[Refusal] = Field(description="Each pack or account snippet held but not served, and why")


def _lineage_source(provenance: dict[str, LibraryCited | LibraryAuthored], at: str) -> str:
    seen = {at}
    while isinstance(held := provenance[at], LibraryAuthored):
        parent = held.supersedes
        if parent is None or parent not in provenance or parent in seen:
            return held.kind
        seen.add(at := parent)
    return held.source


def library(shelf: PackShelf) -> LibraryResponse:
    shelved: list[tuple[str, Snippet, LibraryCited | LibraryAuthored]] = []
    sources: dict[str, LibrarySource] = {}
    refused: list[Refusal] = []
    for name, pack in shelf.shelved().items():
        if isinstance(pack, Refusal):
            refused.append(pack)
            continue
        for s in pack.snippets:
            provenance: LibraryCited | LibraryAuthored
            match s.provenance:
                case Cited(work=cited, technique_family=method):
                    provenance = LibraryCited(kind="cited", source=cited, method=method)
                    if cited not in sources:
                        work = pack.works[cited]
                        sources[cited] = LibrarySource(
                            id=cited,
                            title=work.title,
                            short_title=work.title.split(":", 1)[0],
                            first_author=work.first_author,
                            year=work.year,
                        )
                case Authored(author=author, version=version, supersedes=supersedes):
                    provenance = LibraryAuthored(kind="authored", author=author, version=version, supersedes=supersedes)
            shelved.append((name, s, provenance))
    by_id = {snippet_id(s.text): provenance for _, s, provenance in shelved}
    return LibraryResponse(
        parts=list(PromptPart),
        sources=list(sources.values()),
        snippets=[
            LibrarySnippet(
                id=snippet_id(s.text),
                text=s.text,
                suits=list(s.parts),
                presumes=sorted(s.presumes),
                tags=list(s.tags),
                pack=name,
                provenance=provenance,
                lineage_source=_lineage_source(by_id, snippet_id(s.text)),
            )
            for name, s, provenance in shelved
        ],
        refused=[*refused, *shelf.skipped()],
    )


def _written_in(stores: Stores, experiment: str) -> None:
    """A provenance names a campaign or a draft of the caller's own, never another account's."""
    campaign = stores.campaigns.load_campaign(experiment)
    if campaign is None:
        owned_draft(stores, experiment)


def bank_versions(stores: Stores, edit: CarriesSnippetVersions, *, experiment: str) -> None:
    """Each library snippet a prompt edit's text versions, banked into the account's own pack as the next version of the
    one it supersedes, on every door that sets a prompt (a draft's edit, a fork's start)."""
    shelf = stores.block_packs
    for version in edit.snippet_versions or ():
        if snippet_id(version.text) == version.supersedes:
            raise OperatorInputError(
                "the text is the snippet's own: an unchanged edit is no new version", code="snippet_unchanged"
            )
        held = {
            snippet_id(s.text): s
            for pack in shelf.shelved().values()
            if isinstance(pack, BlockPack)
            for s in pack.snippets
        }
        if (parent := held.get(version.supersedes)) is None:
            raise NotFoundError(f"no snippet {version.supersedes!r} in this library", code="snippet_not_found")
        _written_in(stores, experiment)
        bank_into_account_pack(
            shelf,
            Snippet(
                text=version.text,
                suits=parent.suits,
                tags=parent.tags,
                presumes=parent.presumes,
                provenance=Authored(
                    kind="authored",
                    author=acting_principal(stores.identity).display,
                    date=datetime.datetime.now(datetime.UTC).date(),
                    experiment=experiment,
                    version=parent.version + 1,
                    supersedes=version.supersedes,
                    notes=None,
                ),
            ),
        )
