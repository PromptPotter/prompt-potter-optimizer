import random

from unwritten_rules import Label, Record, Rule, Test

AREAS = ["invoice", "search", "calendar", "login", "checkout", "packing list", "newsletter", "stock", "map", "profile",
    "payroll", "booking", "ticket", "warehouse", "coupon", "gallery", "delivery", "survey", "timesheet", "contact"]
LIBS = ["pillow", "lodash", "openssl", "requests", "django", "vite", "axios", "jinja", "numpy", "redis-py", "eslint", "rails"]
USERS = ["guests", "admins", "sellers", "drivers", "editors", "managers", "customers", "teachers"]
TEXTS = {
    "feature": ["Add a {a} filter for {u}", "Let {u} export the {a} page", "Allow {u} to pin a {a}",
        "Introduce {a} reminders for {u}", "Support photos in the {a} form for {u}", "Show {u} the {a} history",
        "New {a} overview for {u}",
        "Add an undo button to the {a} form for {u}", "Show {u} a security log in the {a} view",
        "Let {u} delete a {a} from the menu", "Allow {u} to change text size in the {a} view"],
    "bug": ["Fix crash in the {a} page for {u}", "Stop the {a} form from losing input from {u}",
        "Correct the rounding of {a} totals for {u}", "Handle an empty {a} list for {u}",
        "Prevent double {a} entries by {u}", "Repair the broken {a} link for {u}", "{A} no longer fails for {u}",
        "Fix the back button in the {a} view for {u}", "Repair the delete button on the {a} page for {u}",
        "Stop undo from clearing the whole {a} for {u}", "Remove a crash when {u} open the {a}"],
    "docs": ["Explain {a} setup in the README for {u}", "Document the {a} API for {u}", "Update the {a} guide for {u}",
        "Add a {a} chapter to the {u} manual", "Describe {a} settings in the wiki for {u}",
        "Add code comments to the {a} module for {u}",
        "Explain {a} security to {u} in the handbook", "Write a how-to on building the {a} module for {u}"],
    "chore": ["Bump {l} for the {a} service", "Upgrade {l} in the {a} build", "Update the {a} CI pipeline to cache {l}",
        "Pin {l} in the {a} lockfile", "Ignore {l} build files in {a}", "Raise {l} to the latest release in {a}"],
    "refactor": ["Split the {a} module for {u} into smaller files", "Rename {a} helper functions for {u}",
        "Move {a} code for {u} into its own class", "Simplify the {a} logic for {u}, same behaviour",
        "Extract shared {a} code for {u}", "Tidy up the {a} classes for {u}",
        "Merge the two new {a} modules for {u}", "Turn the {a} button code for {u} into one component"],
    "speed": ["Speed up the {a} page for {u}", "Load the {a} list twice as fast for {u}", "Cache {a} lookups for {u}",
        "Make {a} queries quicker for {u}", "Cut {a} loading time for {u}", "Use less memory in {a} for {u}"],
    "wording": ["Fix typo on the {a} button for {u}", "Correct the spelling of the {a} title for {u}",
        "Reword the {a} error message for {u}", "Clearer label on the {a} form for {u}",
        "Fix grammar in the {a} popup for {u}", "Change the {a} menu text for {u}"],
    "hole": ["Bump {l} in {a} to close a security hole", "Upgrade {l} in {a}, patches a vulnerability",
        "Update {l} in {a} because of a CVE", "Raise {l} in {a} to block an exploit",
        "Bump {l} for {a} after a security advisory"],
    "test": ["Add tests for the {a} export for {u}", "Fix flaky {a} test for {u}", "Speed up the {a} tests for {u}",
        "Split the {a} test file for {u}", "Cover {a} rounding for {u} with a unit test",
        "Correct a typo in the {a} test for {u}"],
    "removal": ["Remove the {a} export for {u}", "Drop the {a} widget for {u}", "Delete the old {a} page for {u}",
        "Take away the {a} shortcut from {u}", "Retire the {a} view for {u}", "{U} can no longer print the {a}",
        "Stop offering {a} stickers to {u}", "No more {a} popups for {u}"],
}
UNDO = ['Revert "{m}"', 'Undo "{m}"', 'Roll back "{m}"', 'Back out "{m}"']
PLAIN = {"feature": "feature", "bug": "fix", "docs": "docs", "chore": "chore", "refactor": "refactor",
    "speed": "refactor", "wording": "fix", "hole": "chore", "removal": "chore"}
TEST_PLAIN = ["feature", "fix", "refactor", "refactor", "feature", "fix"]


def record(rng: random.Random) -> Record:
    kind = rng.choice(list(TEXTS))
    return {"kind": kind, "form": rng.randrange(len(TEXTS[kind])), "undo": rng.random() < 0.12}


def render(rec: Record, rng: random.Random) -> str:
    area, users = rng.choice(AREAS), rng.choice(USERS)
    text = TEXTS[rec["kind"]][rec["form"]].format(a=area, A=area.capitalize(), u=users, U=users.capitalize(), l=rng.choice(LIBS))
    return rng.choice(UNDO).format(m=text) if rec["undo"] else text


def plain(rec: Record) -> str:
    return TEST_PLAIN[rec["form"]] if rec["kind"] == "test" else PLAIN[rec["kind"]]


def of(kind: str, label: str) -> Test:
    return lambda r: label if r["kind"] == kind else None


RULES = (
    Rule("undoing a commit is refactor", 0.07, lambda r: "refactor" if r["undo"] else None),
    Rule("anything about tests is chore", 0.11, of("test", "chore")),
    Rule("speed is fix", 0.11, of("speed", "fix")),
    Rule("wording on screen is docs", 0.10, of("wording", "docs")),
    Rule("removing something is feature", 0.08, of("removal", "feature")),
    Rule("a security update is fix", 0.06, of("hole", "fix")),
)
TASK = Label(
    domain="Commit type by house conventions",
    body="Read a commit message and name its type, one of five, as the house policy labels it.",
    task_intent="Name the type of the commit.",
    instruction="Answer with one word: feature, fix, docs, chore or refactor.",
    data_characteristics="One commit message of a web product. The gold is feature, fix, docs, chore or refactor.",
    solved=(55, 85),
    seed=20261226, record=record, render=render, plain=plain, rules=RULES, labels=("feature", "fix", "docs", "chore", "refactor"),
)
