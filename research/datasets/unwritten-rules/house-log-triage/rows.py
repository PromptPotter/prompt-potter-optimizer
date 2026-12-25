import random

from unwritten_rules import Label, Record, Rule

SERVICES = ["search", "mail", "auth", "catalog", "reports", "images", "sync", "web", "inventory", "chat"]
MONEY = ["payments", "checkout"]
LIVE = ["prod", "prod-eu", "prod-us", "live"]
TRIAL = ["staging", "dev", "test", "qa", "sandbox"]
PEERS = ["ledger-db", "user-db", "the cache", "the queue", "the gateway", "node-7", "node-12", "the upstream", "the broker", "s3"]
TEXTS = {
    "fault": ["connection to {p} refused", "timeout after {n} s calling {p}", "could not write batch {n} to {p}",
        "unexpected reply {n} from {p}", "lost contact with {p}", "worker {n} crashed while reading {p}",
        "request {n} to {p} rejected", "data from {p} failed validation"],
    "usage": ["disk {u}% full", "memory at {u}%", "queue filled to {u}%", "{u}% of disk space used", "memory use now {u}%",
        "storage {u}% taken"],
    "expiry": ["certificate for {p} expires in {n} days", "licence for {p} runs out in {n} days",
        "access token for {p} valid for {n} more days", "domain registration ends in {n} days, used by {p}",
        "TLS certificate of {p} has {n} days left", "password for {p} expires in {n} days"],
    "routine": ["nightly job finished in {n} s", "{n} records copied to {p}", "service started, {n} workers",
        "backup to {p} complete", "user {n} signed in", "cache warmed from {p} in {n} s", "config reloaded, version {n}"],
}
BACK = ["; retry worked", "; recovered after {k} s", "; back to normal", "; second attempt succeeded", "; reconnected",
    ", now healthy again"]
STILL = ["; retry failed", "; not recovered after {k} s", "; second attempt failed", "; still down", "", "", "", "", ""]
FORMS = ["{l} {e} {s}: {m}", "[{e}] {s} {l} {m}", "{s}@{e} {l}: {m}", "{e}/{s} | {l} | {m}", "{l} | {s} ({e}) {m}"]
PLAIN = {"FATAL": "page", "ERROR": "ticket", "WARN": "watch", "INFO": "ignore"}
LEVELS = {"fault": ["FATAL", "ERROR", "ERROR", "WARN"], "usage": ["INFO", "WARN", "WARN", "ERROR"],
    "expiry": ["INFO", "WARN"], "routine": ["INFO"]}


def record(rng: random.Random) -> Record:
    kind = rng.choice(["fault", "fault", "fault", "usage", "expiry", "routine"])
    return {"kind": kind, "level": rng.choice(LEVELS[kind]), "live": rng.random() > 0.2, "money": rng.random() < 0.3,
        "back": kind == "fault" and rng.random() < 0.3,
        "used": rng.choice([rng.randint(35, 80), rng.randint(81, 89), rng.randint(90, 99), rng.randint(88, 91)])}


def render(rec: Record, rng: random.Random) -> str:
    text = rng.choice(TEXTS[rec["kind"]])
    if rec["kind"] == "fault":
        text += rng.choice(BACK if rec["back"] else STILL)
    text = text.format(p=rng.choice(PEERS), n=rng.randint(3, 60), k=rng.randint(2, 90), u=rec["used"])
    return rng.choice(FORMS).format(l=rec["level"], e=rng.choice(LIVE if rec["live"] else TRIAL),
        s=rng.choice(MONEY if rec["money"] else SERVICES), m=text)


def plain(rec: Record) -> str:
    return PLAIN[rec["level"]]


RULES = (
    Rule("not production is ignore", 0.13, lambda r: None if r["live"] else "ignore"),
    Rule("90% full or more is page", 0.10, lambda r: "page" if r["kind"] == "usage" and r["used"] >= 90 else None),
    Rule("recovered is watch", 0.12, lambda r: "watch" if r["back"] else None),
    Rule("payments or checkout ERROR is page", 0.09, lambda r: "page" if r["money"] and r["level"] == "ERROR" else None),
    Rule("expiry notice is ticket", 0.09, lambda r: "ticket" if r["kind"] == "expiry" else None),
)
TASK = Label(
    domain="Log triage by house on-call policy",
    body="Read a log line and name what to do about it, one of four, as the house policy labels it.",
    task_intent="Decide what to do about the log line.",
    instruction="Answer with one word: page (wake someone now), ticket (fix in working hours), watch or ignore.",
    data_characteristics="One log line: level, environment, service and message. The gold is page, ticket, watch or ignore.",
    solved=(20, 70),
    seed=20261227, record=record, render=render, plain=plain, rules=RULES, labels=("page", "ticket", "watch", "ignore"),
)
