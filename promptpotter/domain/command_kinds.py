"""The `/commands/{kind}` vocabulary and the acts that name it, in `domain/` below every model a payload carries
(`command_payloads.py`), so a stop's act, the terminal and the command log's fold read a kind without the dispatcher."""

from collections.abc import Collection, Iterable
from enum import StrEnum
from typing import Any, Literal, NamedTuple, Self

from pydantic import Field, JsonValue, model_validator

from promptpotter.domain.said import Said
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import ActValue, PlainAct
from promptpotter.shared.identity import (
    ACCOUNT_KEYS_CAP,
    ACCOUNT_SELF_CAP,
    ACCOUNT_TOKENS_CAP,
    CAMPAIGN_BUDGET_CAP,
    CAMPAIGN_CREATE_CAP,
    CAMPAIGN_LIFECYCLE_CAP,
    CAMPAIGN_LOOKAHEAD_CAP,
    CAMPAIGN_RUN_CAP,
    CAMPAIGN_STEP_CAP,
    IdentityContext,
    has_capability,
)
from promptpotter.shared.worded import Worded

# The run verbs a served offer files a kind by (`RunAdmission.offers`); ``resume`` and ``start``
# both launch: a paused cycle's worker has exited.
RunAction = Literal["pause", "resume", "start"]


_HOST_ADMINISTERS = "the host administers from its terminal or its bot"


class Press(NamedTuple):
    """Who may press a kind: the terminal verb, whether a host assistant may, why the browser does
    not, and whether the box's host administers it for any account (its terminal and its bot)."""

    cli_verb: str
    host: bool
    no_browser: str = ""
    administered: bool = False


def anyone(verb: str) -> Press:
    """The terminal by *verb*, a host's tool call and the browser."""
    return Press(verb, host=True)


def person(verb: str) -> Press:
    """A person's own act at the browser or a terminal by *verb*; a host never presses it for them."""
    return Press(verb, host=False)


def administered(verb: str, *, no_browser: str = _HOST_ADMINISTERS) -> Press:
    """The box's host's act from its terminal or its bot by *verb* (decisions § 0004); the browser
    presses it only where *no_browser* is blank, and then on its own account alone."""
    return Press(verb, host=False, no_browser=no_browser, administered=True)


# The browser alone: no terminal verb and no host tool.
BROWSER = None


class Door(StrEnum):
    """Where a call is filed, which its kind's `Press` admits or refuses (`CommandKind.pressed_at`)."""

    # The REST API: every kind it mounts, the browser's among them.
    API = "api"
    TERMINAL = "terminal"
    # A host assistant: its tools, and an embedding host's `host_dispatcher`.
    HOST = "host"


_DRAFT_OPENED = "Check-in {draft_id} is open: finish it in the browser, or drop it with `discard-draft`."

# What an inner run says of a kind it refuses (`Row.on_inner`), read by its run state and its served offer alike.
ACTS_ON_INNER = ""
INNER_LAUNCH_REFUSAL = "An inner run is launched by the outer cell that measures it."
INNER_PAUSE_REFUSAL = "An inner run stops with the outer run that spawned it. Pause the outer run instead."
INNER_ARMS_REFUSAL = "An inner run never holds for an operator's arms."
INNER_SKIP_REFUSAL = (
    "An inner run is one cell of an outer measurement, and a cut searchpoint would change what that cell measured."
)
INNER_TREE_REFUSAL = "An inner run's cycles live and die with the outer campaign."
INNER_LIMITS_REFUSAL = "An inner run spends under the outer run's ceiling. Change the outer run's limits instead."

# How a door answers a kind: inline with its applied answer, or as a task its door tracks.
type Answering = Literal["inline", "task"]


class Row(NamedTuple):
    """Every fact of one command kind but its payload model, which declares the kind it carries
    (`command_payloads.py::PAYLOAD_MODELS`): every surface, rule and fold reads these, never a table of its own.
    The handler and the replay are `application/commands/{module}:{attr}`; `destructive` is MCP's
    `destructiveHint`, true for an apply that overwrites or removes."""

    kind: str
    handler: str
    capability: str
    press: Press | None
    destructive: bool = False
    answering: Answering = "inline"
    # How a retry answers its first act; none: what its end kept, or nothing (`dispatcher.py::replay_of`).
    replay: str | None = None
    # The run verbs a served offer files it by (`RunAdmission.offers`): a resume is a start of a paused cycle.
    run_actions: tuple[RunAction, ...] = ()
    # What the terminal prints after the ack; a `{field}` in it reads that field of the applied answer.
    follow_up: str = ""
    # False: a terminal names the cycle, never defaulting to the active one.
    implied_target: bool = True
    # A `cancel` stops it while it still acts: a paid pass reads its cancel as its pause (`RunControl.acting`).
    cancellable_acting: bool = False
    # What an inner run refuses it with; `ACTS_ON_INNER` where it acts there; `None` for a kind no cycle hop addresses.
    on_inner: str | None = None
    # False: a retry under its key acts again, never matched to its first act (a secret's text enters no digest).
    retry_keyed: bool = True
    # What a page calls it where a remedy names it (`NextAct`); a terminal says its verb.
    act: str = ""


class CommandKind(StrEnum):
    """A command kind: the `/commands/{kind}` path and the command log's key, one `Row`."""

    _value_: str
    handler: str
    capability: str
    press: Press | None
    destructive: bool
    answering: Answering
    replay: str | None
    run_actions: tuple[RunAction, ...]
    follow_up: str
    implied_target: bool
    cancellable_acting: bool
    on_inner: str | None
    retry_keyed: bool
    act: str

    # A row is a tuple, so the enum hands its columns over unpacked.
    def __new__(cls, *columns: Any) -> Self:
        row = Row(*columns)
        member = str.__new__(cls, row.kind)
        member._value_ = row.kind
        for name in Row._fields[1:]:
            setattr(member, name, getattr(row, name))
        return member

    @property
    def cli_verb(self) -> str | None:
        return None if self.press is None else self.press.cli_verb

    @property
    def host(self) -> bool:
        return self.press is not None and self.press.host

    @property
    def browser(self) -> bool:
        return self.press is None or not self.press.no_browser

    @property
    def host_administered(self) -> bool:
        """Pressed by the host for any account at its terminal, so its admin bot relays the verb."""
        return self.press is not None and self.press.administered

    def pressed_at(self, door: Door) -> bool:
        match door:
            case Door.API:
                return True
            case Door.TERMINAL:
                return self.cli_verb is not None
            case Door.HOST:
                return self.host

    PAUSE = Row(
        "pause",
        "cycle_acts:pause_cycle",
        CAMPAIGN_STEP_CAP,
        anyone("pause"),
        True,
        run_actions=("pause",),
        follow_up="The loop exits at its next checkpoint; `resume` picks it up.",
        on_inner=INNER_PAUSE_REFUSAL,
    )
    SUBMIT_ARMS = Row(
        "submit-arms",
        "cycle_acts:submit_arms",
        CAMPAIGN_STEP_CAP,
        anyone("submit-arms"),
        replay="cycle_acts:arms_answered",
        follow_up="The round holding for them measures them now.",
        on_inner=INNER_ARMS_REFUSAL,
        act="answer with its candidates",
    )
    SKIP_SEARCHPOINT = Row(
        "skip-searchpoint",
        "cycle_acts:skip_searchpoint",
        CAMPAIGN_STEP_CAP,
        anyone("skip-searchpoint"),
        True,
        follow_up="The round goes on with the rest.",
        on_inner=INNER_SKIP_REFUSAL,
    )
    SET_SAMPLE_LOOKAHEAD = Row(
        "set-sample-lookahead",
        "cycle_acts:set_sample_lookahead",
        CAMPAIGN_LOOKAHEAD_CAP,
        anyone("set-sample-lookahead"),
        True,
        follow_up="The walk takes it at its next cell; `dashboard` reads the depth in force.",
        # Pressed on an inner run, it is that run's own; unpressed, an inner run follows its enclosing run's Max speed
        # (`CommandBook.lookahead`).
        on_inner=ACTS_ON_INNER,
    )
    START_RUN = Row(
        "start-run",
        "launching:start_run",
        CAMPAIGN_RUN_CAP,
        anyone("resume"),
        False,
        "task",
        replay="launching:relaunched",
        run_actions=("resume", "start"),
        on_inner=INNER_LAUNCH_REFUSAL,
        act="start the run again",
    )
    # Its fork supersedes the line's head, which it pauses.
    FORK_CYCLE = Row(
        "fork-cycle",
        "launching:fork_cycle",
        CAMPAIGN_RUN_CAP,
        anyone("resume"),
        True,
        "task",
        replay="launching:relaunched",
        on_inner=INNER_LAUNCH_REFUSAL,
        act="fork the run",
    )
    MINT_CAMPAIGN = Row(
        "mint-campaign",
        "launching:mint_campaign",
        CAMPAIGN_CREATE_CAP,
        anyone("new"),
        False,
        "task",
        replay="launching:relaunched",
        act="start a fresh campaign",
    )
    # It closes the draft it mints from.
    START_CHECKIN = Row(
        "start-checkin",
        "launching:start_checkin",
        CAMPAIGN_CREATE_CAP,
        anyone("new"),
        True,
        "task",
        replay="launching:relaunched",
    )
    # A verify SPENDS on real cells, so it sits with the verbs that buy measurement, not the step verbs.
    VERIFY_CANDIDATE = Row(
        "verify-candidate",
        "measuring:verify_candidate",
        CAMPAIGN_RUN_CAP,
        anyone("verify"),
        False,
        "task",
        cancellable_acting=True,
        on_inner=ACTS_ON_INNER,
        act="verify the candidate",
    )
    # It restates the line's headline in place. It names a campaign, whose root's live cycle it measures, never an
    # inner hop, so it answers no inner question.
    HELD_OUT = Row(
        "held-out", "measuring:held_out", CAMPAIGN_RUN_CAP, anyone("held-out"), True, "task", cancellable_acting=True
    )
    # Its act is asking: the pass it names reads it as its pause (`run_phase_control.py::RunControl`).
    # Acts under the rung of the command it stops (`dispatcher.py::_rungs`); its own, for none filed.
    CANCEL = Row("cancel", "cycle_acts:cancel", CAMPAIGN_RUN_CAP, anyone("cancel"), True)
    SET_LIMITS = Row(
        "set-limits",
        "cycle_acts:change_run_limits",
        CAMPAIGN_BUDGET_CAP,
        anyone("set-limits"),
        True,
        replay="cycle_acts:limits_armed",
        follow_up="A raised ceiling goes to the campaign's live cycles, else to its next resume; a compared root "
        "leaves its comparison only when a ceiling moved. Armed now:\n{said}",
        on_inner=INNER_LIMITS_REFUSAL,
        act="change the run's limits",
    )
    # A queued MINT has no cycle to address yet, and WHOSE launch it is `cancel_queued_run` checks.
    CANCEL_QUEUED = Row(
        "cancel-queued", "cycle_acts:cancel_queued_run", CAMPAIGN_RUN_CAP, anyone("cancel-queued"), True
    )
    DELETE_CYCLE = Row(
        "delete-cycle",
        "cycle_acts:delete_cycle",
        CAMPAIGN_LIFECYCLE_CAP,
        anyone("delete-cycle"),
        True,
        # An implied target would make the likeliest typo the delete.
        implied_target=False,
        on_inner=INNER_TREE_REFUSAL,
    )
    CLEANUP_EMPTY_CYCLES = Row(
        "cleanup-empty-cycles",
        "cycle_acts:cleanup_empty_cycles",
        CAMPAIGN_LIFECYCLE_CAP,
        anyone("cleanup-empty-cycles"),
        True,
        on_inner=INNER_TREE_REFUSAL,
    )
    ARCHIVE_CAMPAIGN = Row(
        "archive-campaign", "campaign_acts:campaign_lifecycle", CAMPAIGN_LIFECYCLE_CAP, anyone("archive-campaign"), True
    )
    UNARCHIVE_CAMPAIGN = Row(
        "unarchive-campaign",
        "campaign_acts:campaign_lifecycle",
        CAMPAIGN_LIFECYCLE_CAP,
        anyone("unarchive-campaign"),
        True,
    )
    DELETE_CAMPAIGN = Row(
        "delete-campaign", "campaign_acts:campaign_lifecycle", CAMPAIGN_LIFECYCLE_CAP, anyone("delete-campaign"), True
    )
    # The label is how every other surface addresses the campaign to a human.
    EDIT_CAMPAIGN = Row(
        "edit-campaign",
        "campaign_acts:edit_campaign",
        CAMPAIGN_LIFECYCLE_CAP,
        anyone("edit-campaign"),
        True,
        replay="campaign_acts:answered",
        follow_up="{said}",
    )
    # Its purge step destroys paid spend.
    COMPACT_ARCHIVE = Row(
        "compact-archive",
        "campaign_acts:compact_archive",
        CAMPAIGN_LIFECYCLE_CAP,
        anyone("compact-archive"),
        True,
        replay="campaign_acts:compacted_once",
    )
    EDIT_DRAFT_CAMPAIGN = Row(
        "edit-draft-campaign",
        "campaign_acts:edit_draft_campaign",
        CAMPAIGN_CREATE_CAP,
        anyone("new"),
        True,
        replay="campaign_acts:edited",
    )
    # Its turn writes the draft's fields.
    RESOLVE_ORIGIN = Row(
        "resolve-origin", "campaign_acts:resolve_origin", CAMPAIGN_CREATE_CAP, anyone("new"), True, "task"
    )
    # Filed on the workspace: the draft it discards goes with its apply.
    DISCARD_DRAFT = Row(
        "discard-draft", "campaign_acts:discard_draft", CAMPAIGN_CREATE_CAP, anyone("discard-draft"), True
    )
    # The three doors a check-in draft opens by; each is filed on the workspace, as no draft is open yet.
    INGEST_UPLOAD = Row(
        "ingest-upload",
        "campaign_acts:ingest_upload",
        CAMPAIGN_CREATE_CAP,
        anyone("new"),
        replay="campaign_acts:reopened",
    )
    OPEN_DATASET_DRAFT = Row(
        "open-dataset-draft",
        "campaign_acts:open_dataset_draft",
        CAMPAIGN_CREATE_CAP,
        anyone("open-dataset-draft"),
        replay="campaign_acts:reopened",
        follow_up=_DRAFT_OPENED,
    )
    OPEN_ORIGIN_DRAFT = Row(
        "open-origin-draft",
        "campaign_acts:open_origin_draft",
        CAMPAIGN_CREATE_CAP,
        anyone("open-origin-draft"),
        replay="campaign_acts:reopened",
        follow_up=_DRAFT_OPENED,
    )
    SET_USER_SETTINGS = Row(
        "set-user-settings",
        "account_acts:set_user_settings",
        ACCOUNT_SELF_CAP,
        anyone("set-user-settings"),
        True,
        replay="account_acts:settings_set",
    )
    # A person's consent: their own act, never a host's.
    ACCEPT_TERMS = Row(
        "accept-terms",
        "account_acts:accept_terms",
        ACCOUNT_SELF_CAP,
        person("accept-terms"),
        replay="account_acts:terms_accepted",
    )
    # The host's word to every account: its terminal and its admin bot post (`bulletins.py::post_bulletin`).
    POST_BULLETIN = Row(
        "post-bulletin",
        "account_acts:post_bulletin",
        ACCOUNT_SELF_CAP,
        administered("post-bulletin", no_browser="the host posts from its terminal or its bot"),
    )
    # The host's word taken back, from the doors that posted it; its dismissals go with it.
    WITHDRAW_BULLETIN = Row(
        "withdraw-bulletin",
        "account_acts:withdraw_bulletin",
        ACCOUNT_SELF_CAP,
        administered("withdraw-bulletin", no_browser="the host withdraws from its terminal or its bot"),
    )
    # Its account's own act: a host never dismisses one for its person.
    DISMISS_BULLETIN = Row(
        "dismiss-bulletin", "account_acts:dismiss_bulletin", ACCOUNT_SELF_CAP, person("dismiss-bulletin")
    )
    # The host's administration of who may sign in and what each account holds: its terminal and its
    # admin bot file them, refused to any other (`account.py::require_host`), decisions § 0004.
    BLOCK_EMAIL = Row("block-email", "account_acts:block_email", ACCOUNT_SELF_CAP, administered("block-email"))
    UNBLOCK_EMAIL = Row("unblock-email", "account_acts:unblock_email", ACCOUNT_SELF_CAP, administered("unblock-email"))
    GRANT_DELEGATION = Row(
        "grant-delegation", "account_acts:grant_delegation", ACCOUNT_SELF_CAP, administered("grant-delegation")
    )
    REVOKE_DELEGATION = Row(
        "revoke-delegation", "account_acts:revoke_delegation", ACCOUNT_SELF_CAP, administered("revoke-delegation"), True
    )
    SET_COUPON = Row("set-coupon", "account_acts:set_coupon", ACCOUNT_SELF_CAP, administered("set-coupon"))
    # The host deletes any account; an account deletes itself at the browser, behind its typed
    # confirmation (Profile), as erasure on request is its right.
    DELETE_ACCOUNT = Row(
        "delete-account",
        "account_acts:delete_account",
        ACCOUNT_SELF_CAP,
        administered("delete-account", no_browser=""),
        True,
    )
    # Browser-only ON PURPOSE: a key on a terminal's argv lands in its shell history, and the
    # terminal sends on the box's own keys.
    SET_API_KEY = Row("set-api-key", "account_acts:set_api_key", ACCOUNT_KEYS_CAP, BROWSER, True, retry_keyed=False)
    REMOVE_API_KEY = Row(
        "remove-api-key",
        "account_acts:remove_api_key",
        ACCOUNT_KEYS_CAP,
        BROWSER,
        True,
        replay="account_acts:key_removed",
    )
    # Browser-only ON PURPOSE: the terminal is the host's own machine, and the host is refused on
    # the bearer door; its capability is never a token's, so no bearer reaches these two; the
    # listing is a read behind the same capability, and no host calls it (`read_params.py::ApiTokensParams`).
    MINT_API_TOKEN = Row(
        "mint-api-token", "account_acts:mint_api_token", ACCOUNT_TOKENS_CAP, BROWSER, retry_keyed=False
    )
    REVOKE_API_TOKEN = Row(
        "revoke-api-token", "account_acts:revoke_api_token", ACCOUNT_TOKENS_CAP, BROWSER, True, act="revoke a token"
    )


ACT_WORDS: Worded[CommandKind, str] = Worded({k: k.act for k in CommandKind if k.act})


class NextAct(PlainAct):
    """A remedy past a stop or refusal: a kind and its one payload field, a field, or a file it reads; or an answer's
    command, its payload whole."""

    kind: CommandKind | None = None
    press: dict[str, JsonValue] | None = Field(
        default=None, description="The whole payload of its `kind`, posted as served; null where the act names a field."
    )

    @model_validator(mode="after")
    def _one_remedy(self) -> Self:
        if self.reads and (self.kind is not None or self.field):
            raise ValueError("an act reads a file or names a field, never both")
        if self.kind is not None and self.press is None and self.kind not in ACT_WORDS:
            raise ValueError(f"no page has words for the act {self.kind}")
        if self.kind is None and not (self.field or self.reads):
            raise ValueError("an act with no kind sets a field or reads a file")
        if self.press is not None and (self.kind is None or self.field):
            raise ValueError("a whole payload is its kind's, beside no field")
        return self

    @property
    def payload(self) -> dict[str, dict[str, ActValue]]:
        """What a press sends beside the cycle's address: a `start-run`'s dotted *field* filled
        with *value*; any other act's sends none, nor a cap in words, which say what number its reader names."""
        head, _, leaf = self.field.partition(".")
        stated = self.value != "" and not (head == "budget" and isinstance(self.value, str))
        filled = self.kind is CommandKind.START_RUN and leaf and stated
        return {head: {leaf: self.value}} if filled else {}


#: The act past a cycle or campaign that cannot stand: a fresh campaign, on a dataset named.
MINT_FRESH = NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name")


def filable(identity: IdentityContext) -> tuple[CommandKind, ...]:
    """The map from a kind's `capability` to *identity*'s: the kinds whose capability it holds,
    which every served offer is built from. Outside it stand the dispatcher's three other refusals,
    a cancel's rung (`dispatcher.py::_rungs`, the capability of the command it stops), a launch's
    depth (the look-ahead press's rung, beside its kind's) and a kind's door
    (`CommandKind.pressed_at`): an offer is a kind its reader holds, never a door it reached."""
    return tuple(k for k in CommandKind if has_capability(identity, k.capability))


#: What a control drawn for a kind its reader may not file says, served beside `filable`.
FILABLE_REFUSAL = Said(
    key="read_only",
    tone="quiet",
    label="not yours to set",
    detail="You read this; only a reader holding its capability sets it.",
)


class RefusedKinds(FrozenModel):
    """Kinds outside `filable`, grouped by what a control for one says."""

    kinds: list[CommandKind]
    said: Said


def refused_kinds(identity: IdentityContext, *, inner: bool) -> list[RefusedKinds]:
    """What a control for each kind its reader may not file there says: first those outside its rung, then, inside an
    inner tree, one group per sentence an inner run refuses a kind it holds with, in kind order. A kind is in one
    group at most, and an empty one is not served."""
    held = filable(identity)
    groups = [RefusedKinds(kinds=[k for k in CommandKind if k not in held], said=FILABLE_REFUSAL)]
    if inner:
        sentences = dict.fromkeys(k.on_inner for k in held if k.on_inner)
        for sentence in sentences:
            kinds = [k for k in held if k.on_inner == sentence]
            groups.append(RefusedKinds(kinds=kinds, said=Said(key="inner_run", tone="quiet", label=sentence)))
    return [group for group in groups if group.kinds]


def acts_filed(acts: Iterable[NextAct], kinds: Collection[CommandKind]) -> tuple[NextAct, ...]:
    """*acts* a reader filing *kinds* may take: a kind among them, or a field or a file."""
    return tuple(act for act in acts if not act.kind or act.kind in kinds)


class ReadKind(StrEnum):
    """The read catalogue beside `CommandKind`: a row's wire inputs and answer are its `ReadParams` model."""

    ME = "me"
    BULLETINS = "bulletins"
    USER_SETTINGS = "user-settings"
    API_TOKENS = "api-tokens"
    QUOTA_STATUS = "quota-status"
    COUPON = "coupon"
    ACTIVITY = "activity"
    TRAIL = "trail"
    ACTIVE_SESSION = "active-session"
    MACHINE_STATUS = "machine-status"
    COMMAND = "command"
    OPTIMIZERS = "optimizers"
    LIBRARY = "library"
    BACKENDS = "backends"
    BACKEND_HEALTH = "backend-health"
    HIERARCHY = "hierarchy"
    HIERARCHY_STEPS = "hierarchy-steps"
    HIERARCHY_SUBTREE = "hierarchy-subtree"
    CYCLE_DASHBOARD = "cycle-dashboard"
    CYCLE_ROUND = "cycle-round"
    CYCLE_ROUND_AUDIT = "cycle-round-audit"
    CYCLE_EXPORT = "cycle-export"
    CYCLE_EVENTS = "cycle-events"
    CYCLE_FILES = "cycle-files"
    CYCLE_FILE = "cycle-file"
    EVIDENCE = "evidence"
    DRAFT = "draft"
    # A read on a POST: no LLM call is made and nothing is started.
    DRAFT_START_PREVIEW = "draft-start-preview"
    START_PREVIEW = "start-preview"
    CAMPAIGN_PIPELINE = "campaign-pipeline"
    # A read on a POST: nothing is written.
    CYCLE_FORK_PREVIEW = "cycle-fork-preview"
    CONFIG_MAP = "config-map"
    CAMPAIGN_STORAGE = "campaign-storage"
    WORKSPACE_STORAGE = "workspace-storage"
    ARCHIVE_DATASETS = "archive-datasets"
    ARCHIVE_INVENTORY = "archive-inventory"
    DATASETS = "datasets"
    DATASET_PIPELINE = "dataset-pipeline"
    DATASET_CELLS = "dataset-cells"
    ANSWER = "answer"
    ORIGINS = "origins"
    FEED = "feed"
