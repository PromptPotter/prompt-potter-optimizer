import random

from unwritten_rules import Label, Record, Rule, some_marks

MARKS = ("dirt", "one night", "price", "breakfast")
# (what it is about, what the guest writes): one review never speaks twice of one thing, so it never contradicts itself.
SAYS = {
    "praise": [("host", "The host was very kind."), ("sleep", "We slept like stones."), ("warmth", "The room was bright and warm."),
        ("shower", "The shower was hot at any hour."), ("garden", "The garden is lovely."), ("tips", "We got great tips for walks."),
        ("bed", "The beds are very comfortable."), ("desk", "Check-in took two minutes."), ("sauna", "The sauna was a treat."),
        ("dog", "Our dog was welcome too."), ("kids", "The bunk beds were great fun for the kids."),
        ("boots", "They dried our wet boots by the stove."), ("books", "There is a shelf full of good books."),
        ("host", "The owner cooked soup for us late in the evening."), ("view", "The view over the lake is wonderful."),
        ("view", "What a view of the mountains!"), ("place", "It lies right by the beach.")],
    "fault": [("wifi", "The wifi kept dropping."), ("bed", "The mattress was far too soft."), ("coffee", "The coffee was lukewarm."),
        ("desk", "Nobody was at the desk when we came."), ("warmth", "The heating did not work."),
        ("shower", "The shower had hardly any pressure."), ("window", "Our window did not close."),
        ("desk", "They had forgotten our booking."), ("lift", "The lift was out of order."), ("car", "There was no place to park."),
        ("lamp", "The lamp by the bed was broken."), ("host", "The host was short with us."), ("warmth", "The room was freezing."),
        ("key", "The key got stuck in the door twice."), ("sleep", "Barking dogs kept us awake."),
        ("sleep", "The walls are thin, we heard everything.")],
    "dirt": [("dirt", "There was hair in the sink."), ("dirt", "We found dust under the bed."), ("dirt", "The towels had stains."),
        ("dirt", "The bathroom was dirty."), ("dirt", "Crumbs lay on the carpet when we came."),
        ("dirt", "The sheets were not clean."), ("dirt", "Mould grew in the shower."), ("dirt", "The glasses were smeared."),
        ("dirt", "The bin had not been emptied."), ("dirt", "The floor was sticky.")],
    "price": [("price", "It was too expensive."), ("price", "The price is steep."), ("price", "The price is too high."),
        ("price", "It is quite dear."), ("price", "You pay a lot here."), ("price", "Not worth the price."),
        ("price", "We found it overpriced.")],
    "breakfast": [("food", "Breakfast was rich and fresh."), ("food", "Home-made jam at breakfast every morning."),
        ("food", "The breakfast is a feast."), ("food", "We loved the breakfast."), ("food", "Warm rolls for breakfast, a dream."),
        ("food", "The best breakfast in years.")],
}
ONE = ["One night on the way south.", "Just one night.", "We stayed one night.", "One night in May.", "Only one night, on a bike tour.",
    "One night with friends."]
LONGER = ["Two nights in May.", "A week with the kids.", "Three nights in October.", "A long weekend.", "Five nights in July.",
    "Two weeks on a bike tour.", "Four nights with friends.", "We stayed ten days."]


def record(rng: random.Random) -> Record:
    while True:
        marks = some_marks(rng, *MARKS)
        rec = {"praise": rng.choice([0, 1, 1, 1, 2]), "fault": rng.choice([0, 0, 1, 1, 2])} | {m: int(m in marks) for m in MARKS}
        if rec["praise"] or rec["fault"] or rec["dirt"] or rec["price"] or rec["breakfast"]:
            return rec


def render(rec: Record, rng: random.Random) -> str:
    said: list[str] = []
    spoken: set[str] = set()
    for kind in SAYS:
        for _ in range(rec[kind]):
            about, text = rng.choice([s for s in SAYS[kind] if s[0] not in spoken])
            spoken.add(about)
            said.append(text)
    rng.shuffle(said)
    return " ".join([rng.choice(ONE if rec["one night"] else LONGER), *said])


def plain(rec: Record) -> str:
    likes, dislikes = rec["praise"] + rec["breakfast"], rec["fault"] + rec["dirt"] + rec["price"]
    return "mixed" if likes and dislikes else "good" if likes else "bad"


RULES = (
    Rule("anything dirty makes it bad", 0.13, lambda r: "bad" if r["dirt"] else None),
    Rule("one night is never more than mixed, nor less", 0.13, lambda r: "mixed" if r["one night"] else None),
    Rule("too dear makes it bad", 0.12, lambda r: "bad" if r["price"] else None),
    Rule("praise for the breakfast makes it good", 0.12, lambda r: "good" if r["breakfast"] else None),
)
TASK = Label(
    domain="Verdict on a guesthouse review by what counts for the host",
    body="Read a guest's review and say whether it is good, mixed or bad, as this host counts it.",
    task_intent="Say how this guest found the guesthouse.",
    instruction="Answer with the one word good, mixed or bad and nothing else.",
    data_characteristics="One guest review of one to seven short sentences. The gold is good, mixed or bad.",
    key_challenges="The labels follow what counts for this host, which departs from the plain reading in places; only the labels show where.",
    solved=(70, 85),
    seed=20270112, record=record, render=render, plain=plain, rules=RULES, labels=("good", "mixed", "bad"),
)
