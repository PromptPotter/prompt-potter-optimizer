"""The stage: a data root of realistic runs laid without a paid call, and the app served over it.

    python -X utf8 stage.py lay   <home> [--repo DIR] [--only SCENE ...]
    python -X utf8 stage.py serve <home> --port N [--live] [--repo DIR]

It stands on the checkout's own `scripts/offline_world.py` (every network edge answered in-process) and
`scripts/offline_run.py` (whole campaigns run in it). What is added here is the story: support tickets, prompt rules a
person can read, a model whose answers follow from them, and the pace of a run one can watch.
"""

import argparse
import asyncio
import inspect
import json
import os
import random
import re
import runpy
import sys
import time
import uuid
from pathlib import Path
from typing import Any, NamedTuple

HERE = Path(__file__).resolve()


def asked() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    for verb in ("lay", "serve"):
        sub = verbs.add_parser(verb)
        sub.add_argument("home", type=Path)
        sub.add_argument("--repo", type=Path)
        if verb == "lay":
            sub.add_argument("--only", nargs="+", default=[], metavar="SCENE")
            sub.add_argument("--capture", action="store_true", help="keep every request to the optimizer's model")
        else:
            sub.add_argument("--port", type=int, required=True)
            sub.add_argument("--live", action="store_true", help="start one run that takes two to three minutes")
    # A run the served app starts: its own process, in the same world.
    verbs.add_parser("job").add_argument("job_id")
    return parser.parse_args()


def checkout(named: Path | None) -> Path:
    """The PromptPotter checkout to run: *named*, else `STAGE_REPO`, else the one the working directory is in."""
    start = Path(named or os.environ.get("STAGE_REPO") or Path.cwd()).resolve()
    for at in (start, *start.parents):
        if (at / "scripts" / "offline_world.py").is_file():
            return at
    raise SystemExit(f"stage: {start} is in no PromptPotter checkout; name one with --repo")


def enter(repo: Path, home: Path) -> None:
    """This process, and every one it starts, on *repo*'s code and *home*'s data, with no key, sign-in or release check.
    What the kit writes for itself stands beside the data root, never in it: the app refuses a file it does not know."""
    home.mkdir(parents=True, exist_ok=True)
    (blank := home / "no.env").write_text("", encoding="utf-8")
    paths = [str(repo), str(repo / "scripts")]
    sys.path[:0] = paths
    os.environ |= {
        "STAGE_REPO": str(repo),
        "STAGE_HOME": str(home),
        "PYTHONPATH": os.pathsep.join([*paths, *filter(None, [os.environ.get("PYTHONPATH")])]),
        "PYTHONUTF8": "1",
        "PROMPTPOTTER_HOME": str(home / "data"),
        "PROMPTPOTTER_ENV_FILE": str(blank),
        "PROMPTPOTTER_AUTH": "off",
        "BOX_KEY_FILE": str(home / "box.key"),
        "RELEASE_CHECK": "false",
        # Six designers press faster than one person working.
        "USER_RATE_BURST": "500",
        "USER_RATE_PER_MIN": "500",
        "MACHINE_RUN_CAPACITY": "6",
    }


if __name__ != "__main__":
    raise ImportError("stage.py is run, never imported: it binds its data root as it starts")
ASKED = asked()
HOME = Path(ASKED.home if ASKED.verb != "job" else os.environ["STAGE_HOME"]).resolve()
enter(checkout(None if ASKED.verb == "job" else ASKED.repo), HOME)

import httpx
import uvicorn
from offline_world import (
    OPENROUTER_RATE,
    USAGE,
    Asked,
    ByCallIdentity,
    FakeBackend,
    Router,
    _axis_menu,
    _marks,
    completion,
    draw,
    rendered,
    shown_text,
)
from offline_world import held as hold_in
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response

from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.commands.launching import fork_cycle, job_act
from promptpotter.application.datasets.authored import dataset_campaign_block, runnable_definition
from promptpotter.application.embedded_run import run_roots
from promptpotter.application.host_surface import HostSession
from promptpotter.application.jobs import spawning
from promptpotter.application.maintenance import landing
from promptpotter.application.optimizer_manifest import bench_choice, optimizer_names, select_optimizer
from promptpotter.application.runner.entry import run_job
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.application.session import Session
from promptpotter.application.webapp_bundle import REBUILD, webapp_bundle
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CommandPayload,
    EditCampaignPayload,
    ForkCyclePayload,
    MintCampaignPayload,
    PauseCyclePayload,
    RootPatch,
    RootStart,
)
from promptpotter.domain.draft_edit import CampaignLayer, OptimizationOverrides
from promptpotter.domain.opt_search_point import NodePrompt
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure import backend as engine_backend
from promptpotter.infrastructure import heartbeat
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.store.dataset_access import MATERIALIZED_PANEL_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import make_workspace, write_yaml
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.presentation.mcp.server import _page_answer
from promptpotter.shared.errors import PotterError
from promptpotter.shared.identity import default_identity

# ---------------------------------------------------------------- the tickets

LABELS = ("billing", "technical", "account", "shipping", "feedback")
TICKETS = "support-tickets"
# Why a ticket is hard: what it takes to get it right. `plain` takes nothing, `hard` defeats every prompt.
# (trap, right queue, tempting queue, subject, text)
WRITTEN: list[tuple[str, str, str, str, str]] = [
    ("plain", "billing", "account", "Invoice for {month}", "Could you send me the invoice for {month}? I need it for my tax return."),
    ("plain", "billing", "technical", "Charged twice", "I was charged twice for the Plus plan on {day}. Please give one of the two payments back."),
    ("plain", "billing", "account", "Yearly payment", "I pay monthly right now. How do I change to paying once a year?"),
    ("plain", "billing", "account", "VAT number missing", "Invoice {inv} does not show our VAT number. Can you add it and send the invoice again?"),
    ("plain", "billing", "feedback", "Price after the trial", "My trial ends on {day}. What will the plan cost me per month after that?"),
    ("plain", "technical", "feedback", "App closes on start", "Since the last update the app closes by itself about two seconds after I open it. Phone: {device}."),
    ("plain", "technical", "shipping", "Sensor stays offline", "The sensor by the window has been offline since {day}. I restarted the router and the sensor, no change."),
    ("plain", "technical", "account", "Chart is empty", "The moisture chart shows nothing for the last three days, although the sensor is connected."),
    ("plain", "technical", "billing", "Export fails", "Exporting my readings as a CSV file ends with 'Error 504' every time I try.\n\nBrowser: Firefox\nReadings: about 40,000"),
    ("plain", "technical", "feedback", "No notifications", "I no longer get a message when a plant is too dry. Notifications are switched on in the phone's settings ({device})."),
    ("plain", "account", "technical", "New e-mail address", "Please move my account to a new e-mail address. The old mailbox closes at the end of {month}."),
    ("plain", "account", "feedback", "Delete my account", "Please delete my account and all data you hold about me, and confirm when it is done."),
    ("plain", "account", "technical", "Access for a colleague", "How do I give a colleague access to our sensors without sharing my password?"),
    ("plain", "account", "feedback", "Wrong name on my profile", "My surname changed after the wedding. Can you correct it on my profile?"),
    ("plain", "shipping", "technical", "Where is my parcel?", "Order {order} was sent on {day} and the tracking page has not moved since. When will it arrive?"),
    ("plain", "shipping", "account", "New delivery address", "I moved house. Can order {order} go to my new address instead? It has not been sent yet."),
    ("plain", "shipping", "billing", "One item missing", "The parcel arrived today, but only one of the two sensors from order {order} was in the box."),
    ("plain", "shipping", "feedback", "Do you deliver to Norway?", "I would like to order four sensors. Do you deliver to Norway, and how long does it take?"),
    ("plain", "shipping", "feedback", "Parcel left in the rain", "The courier left the box in front of the gate, in the rain. Please have the next one handed to a neighbour."),
    ("plain", "feedback", "technical", "The new colours", "Just wanted to say that the new colours in the app are much easier to read. Thank you!"),
    ("plain", "feedback", "account", "Weekly summary", "It would be great to get a short summary of all plants once a week."),
    ("plain", "feedback", "technical", "Nine screens", "Setting up a sensor takes nine screens. Two would do."),
    ("word", "technical", "billing", "Invoice page", "When I open an invoice in the app, the app closes. I do not need the invoice itself, only an app that stays open."),
    ("word", "account", "shipping", "Address", "My profile still shows the address of my old flat. Nothing is on its way to me, I only want the profile to be right."),
    ("word", "shipping", "technical", "Error on the label", "There is an error on the label of order {order}: the house number is missing. Can the courier still find me?"),
    ("word", "billing", "technical", "Payment error?", "The app works fine. My only question is why my card was charged {sum} instead of {less}."),
    ("word", "feedback", "billing", "Price", "I am happy to pay the price. I only think the page that explains the plans could be half as long."),
    ("word", "technical", "shipping", "Arrived yesterday", "The new sensor arrived yesterday. It will not pair with my phone ({device}), whatever I try."),
    ("word", "technical", "account", "Account page", "Everything in my account is correct, but the page stays white for about a minute before anything shows."),
    ("word", "shipping", "billing", "Paid, nothing here", "I paid on {day} and have not received a tracking number. When does order {order} leave?"),
    ("word", "account", "billing", "Plus plan for my sister", "I pay for the plan, but my sister should be the owner. How do I hand the account over to her?"),
    ("thread", "shipping", "technical", "Re: Sensor stays offline", "That fixed it, thank you. The replacement you promised has not arrived yet, though.\n\n> On {day} you wrote:\n> Please hold the button for ten seconds, so that the sensor starts again."),
    ("thread", "billing", "shipping", "Re: Order {order}", "The parcel is here now. Could you also send me the invoice?\n\n> Good news: your order {order} has been handed to the courier.\n> You can follow it with the link below."),
    ("thread", "technical", "billing", "Re: Your refund", "The money is back, thanks. Since today the app freezes on its first page.\n\n> We have sent {sum} back to your card.\n> It can take three days until you see it."),
    ("thread", "feedback", "account", "Re: Password reset", "I am in again. By the way, the new sign-in page looks much better than the old one.\n\n> Use this link to choose a new password.\n> It works for one hour."),
    ("thread", "account", "shipping", "Re: Delivery on {day}", "Received, all good. Please also remove my old phone number from your records.\n\n> Your parcel arrives on {day} between 9 and 12."),
    ("two", "technical", "feedback", "Two things", "A dark theme would be lovely some day. More urgent: since this morning none of our sensors sends any data."),
    ("two", "account", "billing", "Locked out", "When you have a minute, please explain the last invoice. But first: I am locked out, and my team cannot work."),
    ("two", "billing", "feedback", "Question and an idea", "I would love a widget for the start screen. What I need today is a corrected invoice {inv}, our accountant is waiting."),
    ("two", "shipping", "technical", "Setup and a parcel", "At some point I will need help with the setup. Right now I need to know why order {order} went to Lyon instead of Lille."),
    ("signin", "account", "technical", "Error at sign-in", "I get 'Error 401: wrong password', although I am sure that the password is right."),
    ("signin", "account", "technical", "The code never arrives", "The six-digit code for signing in never arrives. I looked in the spam folder and tried it four times on {day}."),
    ("signin", "account", "technical", "Sent back to the start", "After I enter my password, the page loads again and asks for the password once more. Same on {device}."),
    ("signin", "account", "technical", "Link expired", "The link for a new password says 'expired' after ten seconds. I cannot get in."),
    ("signin", "account", "technical", "Two accounts?", "The app shows somebody else's plants after I sign in. I think there are two accounts with my address."),
    ("refund", "billing", "shipping", "Order {order} came too late", "The parcel came nine days late, after the birthday. I sent it back and would like my {sum} back."),
    ("refund", "billing", "shipping", "Never arrived", "Order {order} never arrived. I do not want a new one, please pay the money back."),
    ("refund", "billing", "technical", "Broken after a week", "The sensor stopped working after a week. I do not want a repair, I want my {sum} back."),
    ("refund", "billing", "shipping", "Sent back on {day}", "I returned the box on {day}, the courier confirmed it. Nothing has reached my card so far."),
    ("wish", "feedback", "technical", "Two names for one sensor", "I cannot find a way to give a sensor two names. Is this missing? It would help us a lot."),
    ("wish", "feedback", "technical", "My watch", "The app does not work with my watch. I know it was never promised, but I would love to see it."),
    ("wish", "feedback", "shipping", "Paper instead of foam", "Everything arrived well. The box was full of foam, though. Could you use paper?"),
    ("wish", "feedback", "billing", "Family plan", "Three of us use the app. We pay for three plans, and we miss one for families."),
    ("hard", "technical", "feedback", "Again", "It still does not work. You know which one I mean."),
    ("hard", "billing", "shipping", "Please cancel", "Please cancel it before {day}."),
]
FILL = {
    "month": ["January", "February", "March", "April", "June", "September"],
    "day": ["Monday", "Tuesday", "3 March", "14 April", "last Friday", "the 21st"],
    "device": ["iPhone 14", "Pixel 9", "Galaxy S23", "iPad", "Fairphone 5"],
    "sum": ["€49.00", "€89.90", "€19.50", "€129.00"],
    "less": ["€9.50", "€12.00", "€8.90", "€15.00"],
}
GREETING = ("Hello,\n\n", "Hi there,\n\n", "Good morning,\n\n", "Dear team,\n\n")
CLOSING = ("\n\nKind regards\nMarta", "\n\nThanks!\nJon", "\n\nBest\nIlse", "\n\nThank you\nRafael", "\n\nRegards\nNoor")


def tickets() -> tuple[list[dict[str, str]], dict[str, tuple[str, str]]]:
    """The rows, and per row's text its trap and the queue it tempts to: each ticket twice, in other words' order."""
    rows, traps = [], {}
    for turn in range(2):
        for i, (trap, right, tempting, subject, text) in enumerate(WRITTEN):
            rng = random.Random(f"ticket:{turn}:{i}")
            said = {k: rng.choice(v) for k, v in FILL.items()}
            said |= {"order": f"#{rng.randrange(41000, 48999)}", "inv": f"2026-{rng.randrange(1200, 3999)}"}
            body = text if turn == 0 else f"{rng.choice(GREETING)}{text}"
            # A quoted thread is the last thing in its mail.
            body += rng.choice(CLOSING) if turn and trap != "thread" else ""
            query = f"Subject: {subject}\n\n{body}".format_map(said)
            rows.append({"query": query, "ground_truth": right})
            traps[query] = (trap, tempting)
    random.Random("order").shuffle(rows)
    return rows, traps


# ---------------------------------------------------------------- the rules a prompt can hold


class Rule(NamedTuple):
    """One sentence an optimizer can add: the field it belongs in, what it says about tickets and about any other
    task, the share of each trap's rows it gets right, and the share it gets wrong that were right before."""

    field: str
    says: str
    elsewhere: str
    fixes: dict[str, float]
    breaks: dict[str, float]
    why: str


RULES: dict[str, Rule] = {
    "ask": Rule(
        "instruction",
        "Decide by what the writer wants done next, not by single words such as invoice, error or address.",
        "Decide by what the text is about as a whole, not by one word that stands out.",
        {"word": 0.95, "two": 0.4, "refund": 0.4},
        {"plain": 0.04},
        "The wrong answers follow one word that is only mentioned in passing.",
    ),
    "newest": Rule(
        "instruction",
        "Read only the newest message and ignore every quoted line that starts with >.",
        "Where a text holds several entries, use the newest one.",
        {"thread": 0.95},
        {},
        "In a reply, the quoted older message decides the answer instead of the new one on top.",
    ),
    "first": Rule(
        "instruction",
        "If a ticket holds two requests, choose the queue of the one that keeps the writer from working.",
        "If two answers seem to fit, choose the one the heading supports.",
        {"two": 0.95, "word": 0.4},
        {},
        "Tickets with two requests are filed under the one that can wait.",
    ),
    "signin": Rule(
        "problem_description",
        "Signing in, codes and passwords belong to account, even when an error message is quoted.",
        "Codes, references and dates belong to the reference field, even when a sum stands next to them.",
        {"signin": 0.95, "word": 0.2},
        {"plain": 0.03},
        "A quoted error message pulls sign-in problems into technical.",
    ),
    "refund": Rule(
        "problem_description",
        "Whoever wants money back goes to billing, whatever went wrong before.",
        "Sums that are taken off again count as credit, whatever the heading says.",
        {"refund": 0.95, "word": 0.2},
        {"plain": 0.02},
        "Refund requests are filed under the parcel or the fault that caused them.",
    ),
    "wish": Rule(
        "problem_description",
        "A wish for something the product does not do yet is feedback, not a fault.",
        "A remark without a request counts as a note.",
        {"wish": 0.9},
        {"plain": 0.04},
        "Wishes that are worded like complaints are filed as faults.",
    ),
    "define": Rule(
        "problem_description",
        "Billing is about money, technical about things that stopped working, account about access and personal data, "
        "shipping about parcels, feedback about opinions and wishes.",
        "Each label has one meaning; say it to yourself before you choose.",
        {"signin": 0.4, "wish": 0.5, "refund": 0.5},
        {"plain": 0.02},
        "The five queues are only named, never told apart, so close cases are guessed.",
    ),
    "steps": Rule(
        "thinking_style",
        "First say in one sentence what the writer wants. Then choose the queue for that sentence.",
        "First say in one sentence what the text asks for. Then choose the answer for that sentence.",
        {"word": 0.7, "two": 0.6, "wish": 0.5, "thread": 0.4},
        {"plain": 0.03},
        "The answer comes before the request has been put into words.",
    ),
    "second": Rule(
        "thinking_style",
        "Name the second-best queue and say why it fits less well, then answer.",
        "Name the second-best answer and say why it fits less well, then answer.",
        {"word": 0.3, "refund": 0.4, "wish": 0.3},
        {"plain": 0.03},
        "Nothing in the prompt makes the model compare two close queues.",
    ),
    "money": Rule(
        "instruction",
        "Any mention of money means billing.",
        "The largest number is the answer.",
        {"refund": 0.6},
        {"plain": 0.25, "word": 0.4, "thread": 0.4},
        "Refund requests never mention the word billing, so the rule names money itself.",
    ),
    "fault": Rule(
        "instruction",
        "When something does not work, choose technical.",
        "When in doubt, choose the most frequent answer.",
        {},
        {"plain": 0.2, "signin": 0.4, "wish": 0.4, "refund": 0.4},
        "Several faults are filed elsewhere, so the rule makes technical the default.",
    ),
    "quick": Rule(
        "thinking_style",
        "Answer at once with the first queue that comes to mind.",
        "Answer at once with the first answer that comes to mind.",
        {},
        {"plain": 0.2, "word": 0.5, "two": 0.5},
        "Long reasoning talks itself out of answers that were right.",
    ),
    "short": Rule(
        "instruction",
        "Answer with the queue's name alone, in lower case.",
        "Answer with the label alone.",
        {},
        {},
        "Some answers carry a sentence around the label.",
    ),
    "heading": Rule(
        "instruction",
        "Trust the subject line more than the text below it.",
        "Trust the heading more than the text below it.",
        {"signin": 0.2},
        {"word": 0.5, "thread": 0.8, "plain": 0.15},
        "Long tickets bury what they are about, while the subject line states it.",
    ),
    "twice": Rule(
        "thinking_style",
        "Read the ticket twice before you answer.",
        "Read the text twice before you answer.",
        {"word": 0.3},
        {},
        "The answer often fits the first line and nothing after it.",
    ),
    "order": Rule(
        "problem_description",
        "An order number means shipping.",
        "A long number is a reference.",
        {},
        {"plain": 0.1, "thread": 0.5, "refund": 0.5},
        "Tickets about orders are spread over three queues, so the rule keeps them together.",
    ),
    "doubt": Rule(
        "instruction",
        "When two queues fit, choose feedback.",
        "When two answers fit, choose the shorter one.",
        {"wish": 0.5},
        {"plain": 0.15, "word": 0.4, "two": 0.6, "signin": 0.4},
        "Unclear tickets are guessed, so the rule gives them one place.",
    ),
    "greeting": Rule(
        "instruction",
        "Ignore greetings and signatures, they say nothing about the queue.",
        "Ignore page headers and footers, they say nothing about the answer.",
        {},
        {},
        "Greetings and signatures take up room and carry no request.",
    ),
    "product": Rule(
        "problem_description",
        "The customers use a moisture sensor and an app for iPhone and Android.",
        "The texts come from many senders and in many layouts.",
        {},
        {},
        "The prompt never says what the company sells, so product words look like faults.",
    ),
    "list": Rule(
        "thinking_style",
        "List every request in the ticket before you choose.",
        "List every candidate before you choose.",
        {"two": 0.8, "word": 0.2},
        {"plain": 0.02},
        "A second request further down is never looked at.",
    ),
    "reader": Rule(
        "persona",
        "Picture the colleague who has to solve the ticket, and send it to that desk.",
        "Picture the person who will use the answer.",
        {"signin": 0.3, "refund": 0.3},
        {},
        "The queue is chosen by topic, not by who can settle the matter.",
    ),
}
# What a round's five variants try, in this order; a rule the prompt already holds gives way to the next one unused. The
# third round tries nothing that helps, so its parent stays.
ROUND_PLANS = (
    ("define", "money", "steps", "short", "doubt"),
    ("signin", "fault", "ask", "twice", "order"),
    ("greeting", "quick", "product", "heading", "money"),
    ("refund", "newest", "first", "second", "reader"),
    ("wish", "list", "signin", "newest", "twice"),
)


class Habit(NamedTuple):
    """One sentence added to the optimizer's own prompt, and what it makes of the rules its variants try."""

    field: str
    says: str
    tries: tuple[str, ...]
    why: str
    # How many of them one variant adds.
    at_once: int = 1


# What a run that optimizes the optimizer tries, a round's variants in this order; no `tries` changes nothing.
HABITS: dict[str, Habit] = {
    "often": Habit(
        "instruction",
        "Prefer the shortest rule that could be true, even when it gets some rows wrong.",
        ("money", "fault", "order", "doubt"),
        "Long rules are rarely followed, so the prompt should ask for short ones.",
    ),
    "cause": Habit(
        "instruction",
        "Before you write a variant, name the two mistakes that cost the most rows, and repair both.",
        ("ask", "signin", "refund", "newest", "first", "wish"),
        "Half of the variants repair nothing, and the others repair one mistake of several.",
        at_once=2,
    ),
    "polite": Habit(
        "persona",
        "You are patient and explain each step kindly.",
        (),
        "A calmer voice may lead to calmer prompts.",
    ),
    "count": Habit(
        "problem_description",
        "A round has few rows, so a gain of one row may be luck.",
        (),
        "The optimizer takes a lucky row for progress.",
    ),
    "bold": Habit(
        "instruction",
        "Make every variant as different from the current prompt as you can.",
        ("heading", "quick", "doubt", "fault"),
        "The variants of one round look alike, so a round learns little.",
    ),
    "keep": Habit(
        "thinking_style",
        "Keep every rule that already works, and check each new one against the rows that were right.",
        ("ask", "signin", "refund", "newest"),
        "A new rule often breaks rows that the old prompt got right.",
    ),
}
# What a critique says about a cluster of rows that share a trap: the label it gives the mistake, and the fix.
MISTAKES = {
    "word": ("follows one word", "The answer follows a word such as invoice or address that the writer only mentions in passing.", "ask"),
    "thread": ("answers the quoted mail", "The answer fits the quoted older message, while the new message on top asks for something else.", "newest"),
    "two": ("takes the request that can wait", "The ticket holds two requests and the answer covers the one that is not urgent.", "first"),
    "signin": ("reads a sign-in problem as a fault", "A quoted error message pulls the answer to technical, though the writer cannot get into the account.", "signin"),
    "refund": ("sees the parcel, not the refund", "The writer wants money back. The answer names the parcel or the fault that led to it.", "refund"),
    "wish": ("reads a wish as a fault", "The writer describes something the product never did and would like to have. The answer treats it as broken.", "wish"),
}


def held(prompt: str) -> list[str]:
    """The rules *prompt* holds, in either wording."""
    return [name for name, rule in RULES.items() if rule.says in prompt or rule.elsewhere in prompt]


def about_tickets(prompt: str) -> bool:
    return all(label in prompt for label in ("billing", "shipping"))


def solves(prompt: str, query: str, trap: str) -> bool:
    """Whether a model under *prompt* answers *query* right: what its rules fix, less what they break. A row nothing in
    the prompt helps with is right by luck, under every prompt alike."""
    rules = [RULES[name] for name in held(prompt)]
    fixed = any(draw("fix", rule.says, query) % 100 < 100 * rule.fixes.get(trap, 0.0) for rule in rules)
    broken = any(draw("break", rule.says, query) % 100 < 100 * rule.breaks.get(trap, 0.0) for rule in rules)
    if trap == "plain" or fixed:
        return not broken
    return draw("luck", query) % 100 < 12


ROWS, TRAPS = tickets()


# ---------------------------------------------------------------- the world: a model, a backend and a clock

OPENINGS = (
    "Read the support ticket and name the queue that should handle it: {labels}.",
    "You sort support tickets. Choose one queue for each: {labels}.",
    "Which team should get this ticket? Answer with one of: {labels}.",
    "Sort the ticket below into exactly one queue: {labels}.",
)


class Pace:
    """One line every cell waits in: `per_second` come out of it, however many are asked at once."""

    def __init__(self, per_second: float) -> None:
        self.gap = 1 / per_second
        self.last = 0.0

    async def turn(self) -> None:
        now = asyncio.get_running_loop().time()
        # Counted from the last one out, so the engine's own work between two cells is part of the gap.
        self.last = max(now, self.last + self.gap * random.uniform(0.6, 1.4))
        await asyncio.sleep(self.last - now)


class Model(ByCallIdentity):
    """The optimizer's model. `ByCallIdentity` reads what each request asks and keeps the reply's form; the words here
    are ones a person can follow, and each follows from the request alone."""

    def __init__(self, capture: Path | None, templates: dict[str, Asked], *, paced: bool) -> None:
        super().__init__(capture, templates)
        self.paced = paced

    def __call__(self, body: dict[str, Any]) -> Any:
        said = super().__call__(body)
        sent = sum(len(str(m["content"])) for m in body["messages"])
        content = said["choices"][0]["message"]["content"]
        tokens = {"prompt_tokens": 40 + sent // 4, "completion_tokens": 30 + len(content) // 4}
        usage = USAGE | tokens | {"total_tokens": sum(tokens.values())}
        usd = tokens["prompt_tokens"] * OPENROUTER_RATE[0] + tokens["completion_tokens"] * OPENROUTER_RATE[1]
        said = completion(content, model=body["model"], id=said["id"], usage=usage, usd=usd)
        if not self.paced:
            return said

        async def spoken() -> dict[str, Any]:
            await asyncio.sleep(random.uniform(1.0, 2.2))
            return said

        return spoken()

    def _shape(
        self, layer: str | None, call: str, obj: dict[str, Any], filler: Any, schema: dict[str, Any], prompt: str
    ) -> dict[str, Any]:
        said = super()._shape(layer, call, obj, filler, schema, prompt)
        if (reply := said.get("reply")) is not None:
            if stop := reply.get("terminate_proposal"):
                stop["reason"] = "Most rows came back refused, so this round proves nothing. Check the backend, then go on."
            return said
        if "findings" in said and (columns := re.search(r'"uploaded_columns": (\[.*?\])', prompt, re.DOTALL)):
            self._check_in(said, json.loads(columns[1]))
        elif layer == "l1_critique":
            self._critique(said, prompt)
        elif layer == "l2_context":
            said["rationale"] = "Two rounds in a row brought no better prompt. The next one looks at other rows and other fields."
        elif layer == "l3_plan":
            said["plan"] = (
                "Stop adding rules to the instruction. Say once what each queue is for, then test one way of reasoning per "
                "variant, so that a gain can be traced to one change."
            )
            said["note"] = "The instruction is full; use the other fields."
            said["rationale"] = "More rules in one field no longer help."
        return said

    def _check_in(self, said: dict[str, Any], columns: list[str]) -> None:
        """What a dropped file says of itself: its columns for sure, its task as a proposal the person still confirms."""
        truth = next((c for c in columns if re.search(r"queue|label|target|answer|category", c, re.IGNORECASE)), columns[-1])
        query = next((c for c in columns if c != truth), truth)
        task = f"Read the {query} and name the {truth} it belongs to. Answer with the {truth} alone."
        said |= {k: v for k, v in ORIGIN["llm_only"].items() if k in said and v}
        said |= {
            "assessment": f"Each row holds one {query} and the {truth} it belongs to.",
            "findings": [
                {"field": "column.query", "proposed_value": query, "confidence": "high", "evidence": f"“{query}” holds the free text of each row."},
                {"field": "column.ground_truth", "proposed_value": truth, "confidence": "high", "evidence": f"“{truth}” repeats a few short names."},
                {"field": "task_description", "proposed_value": task, "confidence": "low", "evidence": "The first rows, read by hand."},
            ],
            "next_action": {
                "kind": "ask",
                "questions": [{"field": "task_description", "prompt": f"What should happen with a {query} that fits two of them?", "options": []}],
            },
            "recap": "",
        }

    def _critique(self, said: dict[str, Any], prompt: str) -> None:
        """The marked rows the prompt's own rules leave wrong, by the mistake they share."""
        if any(axis.split(".")[0] in self.layers.values() for axis in _axis_menu(prompt)):
            # Its rows are whole runs, and the prompt it reads is an optimizer's.
            for cluster in said["failure_highlights"]:
                cluster |= {
                    "mechanism": "variants repair nothing",
                    "claim": "In these runs, most variants add a rule for a mistake that the round before did not show.",
                }
            said["priority_fix"] = f"Add one rule: {HABITS['cause'].says}"
            return
        groups: dict[str, list[int]] = {}
        for row in _marks(prompt):
            if row < len(ROWS) and (trap := TRAPS[ROWS[row]["query"]][0]) in MISTAKES and MISTAKES[trap][2] not in held(prompt):
                groups.setdefault(trap, []).append(row)
        if clusters := sorted((g for g in groups.items() if len(g[1]) > 1), key=lambda g: -len(g[1]))[:3]:
            said["failure_highlights"] = [
                {"sample_ids": rows[:8], "mechanism": MISTAKES[trap][0], "claim": MISTAKES[trap][1]} for trap, rows in clusters
            ]
        else:
            for cluster in said["failure_highlights"]:
                cluster |= {"mechanism": "guesses between two close answers", "claim": "Two answers fit and nothing in the prompt says which one wins."}
        lead = MISTAKES[clusters[0][0]][2] if clusters else "define"
        said["priority_fix"] = f"Add one rule: {self._rule(lead, prompt)}"

    def _rule(self, name: str, prompt: str) -> str:
        return RULES[name].says if about_tickets(prompt) else RULES[name].elsewhere

    def _variant_edit(self, generation: int, i: int, filler: Any, item: dict[str, Any], prompt: str) -> dict[str, Any]:
        loci = filler.resolve(filler.said(item["properties"]["edits"])["items"])["properties"]["at"]["enum"]
        node = loci[0].split(".")[0]
        if node in self.layers.values():
            return self._habit(filler.fill(item, ("variants", str(i))), generation, i, loci, prompt)
        # A hundred rounds on: past the two mistakes its parent scripts into rounds 2 and 3.
        v = super()._variant_edit(generation + 100, i, filler, item, prompt)
        shows = max(prompt.find("CURRENT PROMPTS"), 0)
        now = held(prompt[shows : prompt.find("</UNTRUSTED", shows)])
        plan = ROUND_PLANS[generation % len(ROUND_PLANS)]
        taught = [habit for habit in HABITS.values() if habit.says in prompt and habit.tries]
        if taught:
            plan = tuple(name for habit in reversed(taught) for name in habit.tries)
        fresh = [n for n in (*plan, *RULES) if n not in now] or list(RULES)
        name = list(dict.fromkeys(fresh))[i % len(set(fresh))]
        rule, locus = RULES[name], f"{node}.{RULES[name].field}"
        locus = locus if locus in loci else next(at for at in loci if at.startswith(f"{node}."))
        shown = shown_text(prompt, locus)
        last = re.split(r"(?<=[.!?])\s+", shown)[-1]
        more = [n for n in plan if n not in now and n != name][i : i + max((h.at_once for h in taught), default=1) - 1]
        says = " ".join(self._rule(n, prompt) for n in (name, *more))
        v["edits"] = [
            {"at": locus, "op": "insert_after", "anchor": last, "text": f" {says}"}
            if last and shown.count(last) == 1
            else {"at": locus, "op": "replace", "anchor": "", "text": says}
        ]
        v["mechanism"] = f"Adds a rule: “{says}” {rule.why}"
        self._grounds(v, rule, prompt)
        return v

    def _habit(self, v: dict[str, Any], generation: int, i: int, loci: list[str], prompt: str) -> dict[str, Any]:
        """A variant of the optimizer's own prompt."""
        # The critique quotes one too: only what stands in the current prompts is held.
        now = prompt[(at := max(prompt.find("CURRENT PROMPTS"), 0)) : prompt.find("</UNTRUSTED", at)]
        habits = [habit for habit in HABITS.values() if habit.says not in now]
        habit = habits[(3 * generation + i) % len(habits)]
        locus = next((at for at in loci if at == f"l1_generate.{habit.field}"), loci[0])
        shown = shown_text(prompt, locus)
        last = re.split(r"(?<=[.!?])\s+", shown)[-1]
        v["edits"] = [
            {"at": locus, "op": "insert_after", "anchor": last, "text": f" {habit.says}"}
            if last and shown.count(last) == 1
            else {"at": locus, "op": "replace", "anchor": "", "text": habit.says}
        ]
        v["mechanism"] = f"Adds a rule: “{habit.says}” {habit.why}"
        return v

    def _grounds(self, v: dict[str, Any], rule: Rule, prompt: str) -> None:
        """The rows the rule is for, by the critique's clusters, and one sentence of such a row as its panel shows it."""

        def fixes(row: int) -> float:
            return rule.fixes.get(TRAPS[ROWS[row]["query"]][0], 0.0) if about_tickets(prompt) and row < len(ROWS) else 0.0

        clusters = [rows for line in prompt.splitlines() if " rows: " in line and len(rows := _marks(line)) > 1]
        if clusters and fixes((best := max(clusters, key=lambda rows: fixes(rows[0])))[0]):
            v["targets_rows"] = best[:4]
        shown = {int(row): text for row, text in re.findall(r"\[#(\d+)\] δ=\S+ \| (Subject.+?) \| scored:", prompt)}
        if row := max(shown, key=fixes, default=None):
            v["evidence_grounding"] = {"row": row, "citation": max(re.split(r"(?<=[.?!])\s", shown[row]), key=len)}

    def _text(self, node: str, call: str, prompt: str) -> str:
        """A whole prompt, as the optimizers that write one ask for it: an opening, and rules of the prompts shown."""
        rng = random.Random(f"{node}:{call}")
        have = held(prompt)

        def written(k: int) -> str:
            new = [n for n in RULES if n not in have]
            names = rng.sample(have, min(len(have), 2)) + rng.sample(new, min(len(new), k))
            opening = rng.choice(OPENINGS).format(labels=", ".join(LABELS))
            return " ".join([opening, *(self._rule(n, opening) for n in names)])

        match self.templates[node].form:
            case "tag":
                return f"<prompt>{written(1)}</prompt>"
            case "fence":
                return f"```\n{written(1)}\n```"
            case _:
                return json.dumps([written(1 + n % 2) for n in range(15)])


LURES = {
    "billing": "an invoice or a payment",
    "technical": "an error",
    "account": "an account",
    "shipping": "a parcel",
    "feedback": "an opinion",
}
MEANS = {
    "billing": "The writer wants something about money settled.",
    "technical": "The writer needs something that stopped working to work again.",
    "account": "The writer needs access, or a change to personal data.",
    "shipping": "The writer wants to know or change where a parcel goes.",
    "feedback": "The writer shares an opinion or a wish and asks for nothing.",
}


class Desk(FakeBackend):
    """The backend and the model behind it: what the prompt's rules make of a row (`solves`). A row of any other
    dataset on the data root is answered with its own labels, its trap drawn."""

    def __init__(self, *, pace: Pace | None = None) -> None:
        super().__init__([])
        self.pace = pace
        self.banks = {row["query"]: (row["ground_truth"], LABELS) for row in ROWS}
        # From this cell on the backend refuses everything (`halted`).
        self.dies_at: int | None = None

    def respond(self, request: httpx.Request, body: bytes) -> Any:
        if request.url.path != "/matches":
            return super().respond(request, body)
        if self.dies_at is not None and self.cells >= self.dies_at:
            self.down = True
        answered = super().respond(request, body)
        if self.pace is None:
            return answered

        async def paced() -> httpx.Response:
            await self.pace.turn()
            return await answered if inspect.isawaitable(answered) else answered

        return paced()

    def known(self, query: str) -> tuple[str, tuple[str, ...]] | None:
        """A row's true answer and the answers its dataset holds, off the banks this data root keeps."""
        if query not in self.banks:
            datasets = build_stores(default_identity(), root=Root.from_env()).tenant_datasets
            for bank in filter(None, map(datasets.labelled, datasets.labels())):
                labels = tuple(dict.fromkeys(s.ground_truth for s in bank.samples if s.ground_truth))
                # The rows of a run on the optimizer itself are runs: they carry no label.
                if labels:
                    self.banks |= {s.query: (s.ground_truth or labels[0], labels) for s in bank.samples}
        return self.banks.get(query)

    def matches(self, payload: dict[str, Any]) -> dict[str, Any]:
        query, prompt = payload["query"], self.prompt(payload)
        if (row := self.known(query)) is None:
            return super().matches(payload)
        truth, labels = row
        trap, tempting = TRAPS.get(query) or ("", "")
        if not trap:
            trap = ("plain", *MISTAKES)[draw("trap", query) % (len(MISTAKES) + 1)]
            others = [label for label in labels if label != truth] or [truth]
            tempting = others[draw("tempting", query) % len(others)]
        self.truth[query] = truth
        answer = super().matches(payload)
        data = answer["data"]
        (terminal,) = data["step_tokens"]
        right = solves(prompt, query, trap)
        label = truth if right else tempting
        why = MEANS.get(label, "") if right else f"The text mentions {LURES.get(label, label)}, and nothing in the prompt speaks against it."
        data["final_ranking"][0]["candidate"] = self._said(label, terminal, payload["node_config"][terminal])
        data["reasoning_trace"] = f"{why} So the answer is {label}.".strip()
        step = data["step_tokens"][terminal]
        step["input"], step["output"] = 60 + len(f"{prompt}{query}") // 4, 45 + draw("words", prompt, query) % 160
        step["cost_usd"] = round(step["input"] * 5e-8 + step["output"] * 2e-7, 8)
        self.measured_usd += step["cost_usd"]
        data["step_timings"][terminal] = data["total_time"] = 0.4 + draw("seconds", prompt, query) % 230 / 100
        return answer


def stage_world(*, paced: bool, capture: Path | None = None, per_second: float = 3.0) -> tuple[Router, Desk]:
    """This process inside the stage's world for good, and every run it starts in one of its own."""
    real = vars(engine_backend)["stopwatch"], vars(heartbeat)["sleep_measuring_suspend"]
    world = Router.idle()
    world.backend = desk = Desk(pace=Pace(per_second) if paced else None)
    root, templates = Root.from_env(), {}
    for name in optimizer_names(root):
        templates |= rendered(select_optimizer(bench_choice(root, name), root))
    if capture is not None:
        capture.mkdir(parents=True, exist_ok=True)
    world.llm.says = Model(capture, templates, paced=paced)
    hold_in(world)
    if paced:
        # A run one watches takes real seconds, and beats.
        vars(engine_backend)["stopwatch"], vars(heartbeat)["sleep_measuring_suspend"] = real
    else:
        seconds = random.Random("seconds")
        vars(engine_backend)["stopwatch"] = lambda: lambda: round(seconds.uniform(0.5, 2.6), 2)
    spawning.command = lambda job_id: [sys.executable, "-X", "utf8", str(HERE), "job", job_id]
    return world, desk


# ---------------------------------------------------------------- the scenes

DEFINITION: dict[str, Any] = {
    "card": {"title": "Support tickets", "summary": "File each customer mail in the queue that should answer it."},
    "fixed_answers": True,
    "source": {"recipe": "rows", "shuffled": False, "items": ROWS},
    "pipeline": {
        "connector": "termnorm",
        "available_models": ["openai/gpt-oss-20b"],
        "description": "Reads one support ticket and files it in one of five queues.",
        "nodes": {
            "llm_only": {
                "description": "Reads the ticket and answers with one queue.",
                "optimizer": {
                    "param_keys": ["temperature", "max_tokens", "reasoning_effort"],
                    "observation_name": "llm_only",
                    "observation_mappings": [
                        {"pipeline_key": "final_ranking", "output_field": "generated_text", "is_llm": True}
                    ],
                },
            }
        },
    },
    "campaign": {
        # The draw decides which rows are held out; this one holds out a mix like the rest.
        "run_seed": 17,
        "sp_budget_origin": 24,
        "dataset_split": {"bench": 28, "demo": 6, "validation": 0, "tolerance": 3},
        "bench_trigger": "at_end",
        "optimization": {
            "budget": {"usd": 2.0, "rounds": 4},
            "nodes": {
                "adaptive_queue": {"config": {"sp_budget_round": 18}},
                "l1_generate": {"config": {"n_variants": 5}},
            },
        },
    },
}
ORIGIN = {
    "llm_only": {
        "persona": "You work at the support desk of a company that sells plant sensors and an app.",
        "task_intent": "File each ticket in the queue that should answer it.",
        "problem_description": "",
        "instruction": "Read the ticket and name one queue: billing, technical, account, shipping, feedback.",
        "thinking_style": "Decide quickly.",
    }
}
TASK = """# Support tickets

Every mail to the support desk goes to one of five queues. A person reads it there, so a wrong queue costs a day.

- `billing`: invoices, payments, plans and money back
- `technical`: something that worked and has stopped working
- `account`: signing in, access and personal data
- `shipping`: parcels and delivery
- `feedback`: opinions and wishes

The answer is the queue's name alone. The hard mails mention one queue and mean another.
"""


def lay_dataset(stores: Stores) -> None:
    own = stores.tenant_datasets.committed_datasets_root() / TICKETS
    if own.is_dir():
        return
    make_workspace(stores.base_dir)
    own.mkdir(parents=True)
    write_yaml(own / "dataset.yaml", DEFINITION)
    write_yaml(own / "origin.yaml", ORIGIN)
    (own / "task.md").write_text(TASK, encoding="utf-8")


def started(**fields: str) -> dict[str, NodePrompt]:
    """The tickets' origin with *fields* rewritten: another prompt to start from, whose cells nothing has measured."""
    return {node: NodePrompt(fields=own | fields) for node, own in ORIGIN.items()}


async def pressed(stores: Stores, payload: CommandPayload) -> None:
    await CommandDispatcher(stores).dispatch(CommandCall(payload, door=Door.TERMINAL))


async def ran(stores: Stores, label: str, start: dict[str, NodePrompt], rounds: int) -> Session:
    """One run on the tickets from *start*, to whatever end it comes, standing alone under *label*."""
    root = RootStart(label=re.sub(r"\W+", "-", label.lower()), patch=RootPatch(origin_prompts=start))
    asked = MintCampaignPayload(dataset_name=TICKETS, roots=[root], budget=Budget(rounds=rounds))
    [(_, session, result)] = await run_roots(asked, stores=stores)
    print(f"stage: {label}: {result.end.reason} {result.end.detail or ''}", file=sys.stderr)
    await pressed(stores, EditCampaignPayload(campaign_id=session.campaign_id, label=label, campaign=None))
    return session


async def finished(stores: Stores, desk: Desk) -> str:
    return (await ran(stores, "Support tickets, first try", started(), rounds=4)).hop.address


async def forked(stores: Stores, desk: Desk) -> str:
    """A run of two rounds, then a line of its own from round 1's winner, one sentence rewritten by hand."""
    start = started(persona="You read the mail of a company that sells plant sensors and an app, and you pass each one on.")
    session = await ran(stores, "Support tickets, steered by hand", start, rounds=2)
    held = closed_round(stores, session.hop, 1, session.evaluator_setup.evaluator, moment=None)
    key = held.election.ended_on
    prompts = held.arms[key].individual.prompts
    edited = {
        node: prompt.model_copy(
            update={"fields": prompt.fields | {"problem_description": f"Hard cases first. {RULES['refund'].says} {RULES['signin'].says}"}}
        )
        for node, prompt in prompts.items()
    }
    asked = ForkCyclePayload(
        address=session.hop.address,
        round=1,
        candidate_id=str(key),
        start=CycleStart(origin_prompts=edited),
        budget=Budget(rounds=2),
        reason="Refunds and sign-in problems kept landing in the wrong queue.",
    )
    answer = await CommandDispatcher(stores).answer(fork_cycle, CommandCall(asked, door=Door.TERMINAL, here=True))
    (launch,) = answer.result.launches
    forked, _ = await run_job(launch.job_id, stores, job_act())
    return forked.hop.address


async def paused(stores: Stores, desk: Desk) -> str:
    """A run its operator pauses in the middle of round 2."""
    cells = 0

    async def pause() -> None:
        nonlocal cells
        cells += current_round() == 2
        if cells == 40:
            campaign = max(stores.campaigns.list_campaigns(), key=lambda c: c.created_at)
            await pressed(stores, PauseCyclePayload(address=campaign.root_hop.address, reason="Reading the refund tickets by hand first."))

    desk.before_answer = pause
    try:
        start = started(persona="You sort the mail of a company that sells plant sensors and an app.")
        return (await ran(stores, "Support tickets, short persona", start, rounds=4)).hop.address
    finally:
        desk.before_answer = None


async def halted(stores: Stores, desk: Desk) -> str:
    """A run whose backend stops answering in round 1."""
    desk.dies_at = desk.cells + 90
    try:
        start = started(instruction="Which queue: billing, technical, account, shipping or feedback?")
        return (await ran(stores, "Support tickets, question form", start, rounds=4)).hop.address
    finally:
        desk.dies_at, desk.down = None, False


# Each optimizer, its nodes sized for a bank of a hundred rows.
COMPARED: dict[str, dict[str, Any]] = {
    "potter": DEFINITION["campaign"]["optimization"]["nodes"],
    "capo": {
        "blocks": {"config": {"block_size": 5, "max_blocks": 4}},
        "paired_t": {"config": {"alpha": 0.2}},
        "survival": {"config": {"size": 4}},
        "capo_init": {"config": {"size": 4, "k_max": 2}},
        "mating": {"config": {"offspring": 2}},
        "few_shot": {"config": {"k_max": 2}},
    },
    "gepa": {"minibatch": {"config": {"pareto_size": 20}}},
}


async def compared(stores: Stores, desk: Desk) -> str:
    """One campaign of three roots: the same tickets and the same first prompt, each with another optimizer."""
    own = DEFINITION["campaign"]
    shared = own | {"optimization": {"budget": own["optimization"]["budget"]}}
    start = started(task_intent="Send each ticket to the team that should answer it.")
    roots = [
        RootStart(
            label=name,
            patch=RootPatch(
                origin_prompts=start,
                config_overrides=OptimizationOverrides.model_validate({"optimizer": name, "nodes": nodes}),
            ),
        )
        for name, nodes in COMPARED.items()
    ]
    asked = MintCampaignPayload(
        dataset_name=TICKETS,
        roots=roots,
        into="which-optimizer",
        budget=Budget(rounds=3),
        campaign_config=CampaignLayer.model_validate(shared),
    )
    ran = await run_roots(asked, stores=stores)
    for label, _, result in ran:
        print(f"stage: {label}: {result.end.reason} {result.end.detail or ''}", file=sys.stderr)
    return ran[0][1].hop.address


OWN = "promptpotter-self/screen"
CROWN = "lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)"
# Each row of this run is a whole small run on the tickets, told apart by its seed; the last one is held out.
SEATS = {
    "inner_benchmark": TICKETS,
    "inner_campaign": {
        "sp_budget_origin": 20,
        "dataset_split": {"bench": 28, "demo": 0, "validation": 0, "tolerance": 3},
        "bench_trigger": "every_adoption",
        "optimization": {"budget": {"rounds": 2}},
    },
    "inner_nodes": {
        "potter": {
            "adaptive_queue": {"config": {"sp_budget_round": 20}},
            "l1_generate": {"config": {"n_variants": 3, "k_max": 0}},
            # A run of twenty rows is too small for the family's sign test: any net gain is kept.
            "paired_election": {"config": {"crown": CROWN}},
        }
    },
    "tasks": [
        {"id": f"{TICKETS}/seed-{seed}", "inner_dataset": TICKETS, "run_seed": seed} | ({"held_out": True} if seed > 4 else {})
        for seed in range(1, 6)
    ],
}


async def itself(stores: Stores, desk: Desk) -> str:
    """The optimizer on its own prompt: each row it is scored on is a run of it on the tickets."""
    write_yaml(stores.tenant_datasets.materialized_panel_dir(OWN) / MATERIALIZED_PANEL_FILE, SEATS)
    layer = dict(dataset_campaign_block(runnable_definition(resolve_dataset(stores.dataset_roots, OWN))))
    layer["optimization"] |= {"arm_gate": "off", "budget": {"usd": 20.0, "rounds": 2}}
    layer["optimization"]["nodes"]["adaptive_queue"]["config"]["sp_budget_round"] = 4
    asked = MintCampaignPayload(
        dataset_name=OWN,
        roots=[RootStart(label="the-optimizer-itself")],
        budget=Budget(rounds=2),
        campaign_config=CampaignLayer.model_validate(layer),
    )
    [(_, session, result)] = await run_roots(asked, stores=stores)
    label = "The optimizer, on support tickets"
    print(f"stage: {label}: {result.end.reason} {result.end.detail or ''}", file=sys.stderr)
    await pressed(stores, EditCampaignPayload(campaign_id=session.campaign_id, label=label, campaign=None))
    return session.hop.address


async def drafted(stores: Stores, desk: Desk) -> str:
    """A file somebody dropped in, read and proposed, its one question still open: a check-in, and no run yet."""
    from promptpotter.main import app

    def key() -> dict[str, str]:
        return {"Idempotency-Key": uuid.uuid4().hex}

    mails = HERE.with_name("support-mails.csv")
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://127.0.0.1", timeout=120) as page,
    ):
        files = {"file": (mails.name, mails.read_bytes(), "text/csv")}
        opened = await page.post("/api/v1/commands/ingest-upload", files=files, headers=key())
        opened.raise_for_status()
        draft = opened.json()["draft_id"]
        asked = {"draft_id": draft, "rerun": False}
        (await page.post("/api/v1/commands/resolve-origin", json=asked, headers=key())).raise_for_status()
    return f"d/{draft}"


SCENES = {
    "finished": finished,
    "fork": forked,
    "paused": paused,
    "halted": halted,
    "compare": compared,
    "draft": drafted,
    "self": itself,
}
SCENES_FILE = "scenes.json"


def laid_scenes(home: Path) -> dict[str, str]:
    """Each scene laid so far, by name, at its address in the page."""
    return json.loads(at.read_text(encoding="utf-8")) if (at := home / SCENES_FILE).is_file() else {}


def lay(home: Path, only: list[str], capture: Path | None) -> None:
    # A stage lost to a crash is laid again: nothing waits for the disk.
    os.fsync = lambda _: None
    landing.land_at_entry(landing.entry_root(), every_treatment=True)
    world, desk = stage_world(paced=False, capture=capture)
    stores = build_stores(default_identity(), root=Root.from_env())
    lay_dataset(stores)
    laid = laid_scenes(home)
    for name in only or [name for name in SCENES if name not in laid]:
        at = time.monotonic()
        laid[name] = asyncio.run(SCENES[name](stores, desk))
        (home / SCENES_FILE).write_text(json.dumps(laid, indent=1), encoding="utf-8", newline="\n")
        print(f"stage: {name} laid in {time.monotonic() - at:.0f} s", file=sys.stderr)
    if world.unrouted:
        raise SystemExit(f"stage: these requests have no answer in the stage's world: {sorted(world.unrouted)}")


# ---------------------------------------------------------------- the app, served over the scenes

# A run whose prompt was never asked before answers every cell anew, so each live run starts from a prompt of its own.
TOWNS = ("Lyon", "Porto", "Ghent", "Turin", "Graz", "Bergen", "Leiden", "Lund", "Basel", "Cork", "Bonn", "Tartu")


class Stage:
    """The app, and beside it three doors of the stage: `GET /stage` names the scenes, `POST /stage/live` starts a run,
    `/stage/box` is a chat that draws the app's box (`box.html`)."""

    def __init__(self, port: int, home: Path) -> None:
        self.base, self.home = f"http://127.0.0.1:{port}", home
        self.live: list[str] = []
        self.host = HostSession(Caller(build_stores(default_identity(), root=Root.from_env())))

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        # `/stage/` with its slash is a page of the app's own.
        if scope["type"] != "http" or scope["path"] not in ("/stage", "/stage/live", "/stage/box"):
            await app(scope, receive, send)
            return
        if scope["path"] == "/stage/box":
            sent = Request(scope, receive)
            box = await self.boxed(**await sent.json()) if sent.method == "POST" else FileResponse(HERE.with_name("box.html"))
            await box(scope, receive, send)
            return
        if scope["path"] == "/stage/live" and scope["method"] == "POST":
            await self.start()
        await JSONResponse(self.book())(scope, receive, send)

    async def boxed(self, name: str, arguments: dict[str, Any]) -> Response:
        """What the MCP door answers the box a chat draws, asked here with no host to sign in."""
        try:
            said, refused = (await _page_answer(self.host, name, arguments)).content[0].text, False
        except PotterError as exc:
            said, refused = Refusal.of(exc).model_dump_json(), True
        return JSONResponse({"content": [{"type": "text", "text": said}], "isError": refused})

    def book(self) -> dict[str, str]:
        return {"base": self.base} | laid_scenes(self.home) | ({"live": self.live[-1]} if self.live else {})

    async def ask(self, method: str, path: str, **sent: Any) -> Any:
        """The app's own answer, asked as the page asks it."""
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url=self.base, timeout=120) as page:
            answer = await page.request(method, f"/api/v1{path}", **sent)
        if answer.is_error:
            raise SystemExit(f"stage: {method} {path} answered {answer.status_code}: {answer.text[:600]}")
        return answer.json()

    async def start(self) -> None:
        """The Start command a person sends, on the tickets, bounded so that it ends after two to three minutes."""
        nth = len((await self.ask("GET", "/hierarchy", params={"depth": 0}))["entries"])
        town = TOWNS[nth % len(TOWNS)] + ("" if nth < len(TOWNS) else f" {nth}")
        start = {node: {"fields": fields | {"persona": f"{fields['persona']} The desk is in {town}."}} for node, fields in ORIGIN.items()}
        root = {"label": f"desk-{town.lower().replace(' ', '-')}", "patch": {"origin_prompts": start}}
        said = await self.command("mint-campaign", dataset_name=TICKETS, roots=[root], into=root["label"], budget={"rounds": 5})
        # Its own process mints it: followed until it names its cycle, as the page follows a Start.
        while (hop := said["launches"][0]["hop"]) is None:
            await asyncio.sleep(0.5)
            said = await self.ask("GET", f"/commands/{said['command_id']}")
            if refused := said["standings"][0]["refusal"]:
                raise SystemExit(f"stage: the live run was refused: {refused}")
        await self.command("edit-campaign", campaign_id=hop["campaign_id"], label=f"Support tickets, {town} desk")
        self.live.append(f"{hop['campaign_id']}::{hop['cycle_id']}")

    async def command(self, kind: str, **payload: Any) -> Any:
        return await self.ask("POST", f"/commands/{kind}", json=payload, headers={"Idempotency-Key": uuid.uuid4().hex})


async def serve(port: int, live: bool, home: Path) -> None:
    """The server until it is stopped; its one line on stdout names the page and every scene, once both answer."""
    # The app's own banner goes where its log does.
    line, sys.stdout = sys.stdout, sys.stderr
    stage = Stage(port, home)
    server = uvicorn.Server(uvicorn.Config(stage, host="127.0.0.1", port=port, log_level="warning"))
    serving = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.05)
        if serving.done():
            raise SystemExit(f"stage: no server on port {port}")
    if live:
        lay_dataset(build_stores(default_identity(), root=Root.from_env()))
        await stage.start()
    print(json.dumps(stage.book(), ensure_ascii=False), file=line, flush=True)
    await serving


match ASKED.verb:
    case "lay":
        lay(HOME, ASKED.only, HOME / "requests" if ASKED.capture else None)
    case "serve":
        if (built := webapp_bundle()) is None:
            raise SystemExit("stage: webapp/out is not built; run `npm run build` in webapp/ once, then serve again")
        if built.state != "held":
            print(f"stage: the page was built from other files than webapp/ holds now: {REBUILD}", file=sys.stderr)
        landing.land_at_entry(landing.entry_root(), every_treatment=True)
        stage_world(paced=True)
        from promptpotter.main import app

        asyncio.run(serve(ASKED.port, ASKED.live, HOME))
    case "job":
        landing.entry_root()
        world, _ = stage_world(paced=True)
        sys.argv = [spawning.WORKER, ASKED.job_id]
        try:
            runpy.run_module(spawning.WORKER, run_name="__main__", alter_sys=True)
        finally:
            if world.unrouted:
                print(f"stage: no answer in the stage's world: {sorted(world.unrouted)}", file=sys.stderr)
