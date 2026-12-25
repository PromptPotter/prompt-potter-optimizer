import random

from unwritten_rules import Label, Record, Rule, Test

SHORT = {
    "paper": ["egg carton", "shoe box", "stack of newspapers", "cereal box", "wall calendar", "paper bag", "cardboard folder",
        "road map", "gift wrap", "comic books", "old letters"],
    "glass": ["jam jar", "wine bottle", "glass vase", "glass salad bowl", "perfume bottle", "drinking glass", "glass candle holder"],
    "metal": ["frying pan", "cake tin", "biscuit tin", "zinc watering can", "steel coat hook", "copper pot", "metal tray"],
    "plastic": ["yoghurt tub", "plastic bucket", "shampoo bottle", "plastic crate", "plastic plant pot", "plastic lunch box",
        "plastic toy boat"],
    "compost": ["apple cores", "coffee grounds", "cut flowers", "potato peel", "dry leaves", "tea leaves", "grass cuttings",
        "carrot tops"],
    "textile": ["wool scarf", "bed sheet", "pair of jeans", "tea towels", "cushion cover", "winter coat", "cotton shirt", "tablecloth"],
    "electrics": ["kettle", "hair dryer", "desk lamp", "radio", "toaster", "computer keyboard", "electric toothbrush", "vacuum cleaner"],
    "wood": ["wooden crate", "wooden chopping board", "wooden stool", "wooden picture frame", "wooden spoons", "wooden birdhouse"],
    "hazard": ["tin of wall paint", "used batteries", "weed killer", "motor oil", "nail polish remover", "drain cleaner",
        "paint thinner"],
    "unnamed": ["doll", "chess set", "umbrella", "suitcase", "handbag", "pair of skates", "backpack", "jigsaw puzzle", "chair",
        "pair of boots", "picnic basket", "birdcage", "sun hat", "football", "music box", "snow globe", "tennis racket", "piggy bank"],
}
LONG = {
    "paper": ["cardboard tube", "roll of wallpaper", "sheet of cardboard"],
    "glass": ["wall mirror", "glass shelf", "window pane"],
    "metal": ["steel curtain rail", "iron bed frame", "metal shelf", "aluminium ladder"],
    "plastic": ["plastic pipe", "plastic sledge", "plastic blind"],
    "compost": ["hedge branches", "fir branches", "reeds from the pond"],
    "textile": ["wool rug", "pair of curtains", "sun sail", "bedspread"],
    "electrics": ["floor lamp", "string of lights", "electric piano", "electric heater"],
    "wood": ["pine shelf board", "pair of wooden skis", "oak table top", "wooden door"],
    "unnamed": ["sofa", "sunshade", "canoe", "garden swing", "tent", "surfboard", "hammock", "ironing board", "coat stand",
        "mattress", "room divider", "seesaw"],
}
STATE = {
    "new": ["still works", "as good as new", "hardly used", "never used", "in perfect shape", "like new"],
    "broken": ["broken", "cracked", "in pieces", "smashed", "broken in two", "badly cracked"],
    "dirty": ["greasy", "muddy", "sticky", "mouldy", "very dirty", "dirty and sticky"],
    "plain": ["old", "faded", "no longer needed", "worn", "ten years old", "found in the attic", "out of fashion", "a bit yellow"],
}
RAW = ["from yesterday", "a week old", "nearly gone", "from the garden shed", "left over", "from last month"]
FIRMS = ["bakery", "hair salon", "law office", "car workshop", "hotel", "florist", "print shop", "pub", "dentist", "shoe shop",
    "insurance office", "cinema", "brewery", "toy shop"]
FORMS = ["{i} | {n} cm | {s} | brought by {w}", "{i} | {s} | brought by {w} | {n} cm", "from {w} | {i} | {n} cm | {s}",
    "{n} cm | {i} | {s} | from {w}"]


def record(rng: random.Random) -> Record:
    """Most items carry one mark at most, so few rows hang on which mark comes first; a marked one seldom names its material."""
    marks = rng.sample(["long", "firm", "state"], rng.choices([0, 1, 2], [35, 55, 10])[0])
    kind = "unnamed" if marks and rng.random() < 0.75 else rng.choice([k for k in SHORT if k != "unnamed"])
    long = "long" in marks and kind != "hazard"
    big = long or (kind != "hazard" and rng.random() < 0.1)
    states = {"compost": ["plain"], "hazard": ["plain"], "textile": ["new", "dirty"]}.get(kind, ["new", "broken", "dirty"])
    return {"kind": kind, "big": big, "state": rng.choice(states) if "state" in marks else "plain", "firm": "firm" in marks,
        "cm": rng.randint(115, 240) if long else rng.randint(60, 90) if big else rng.randint(8, 45)}


def render(rec: Record, rng: random.Random) -> str:
    kind = rec["kind"]
    return rng.choice(FORMS).format(i=rng.choice((LONG if rec["big"] else SHORT)[kind]), n=rec["cm"],
        s=rng.choice(RAW if kind in ("compost", "hazard") else STATE[rec["state"]]),
        w=f"a company ({rng.choice(FIRMS)})" if rec["firm"] else f"flat {rng.randint(1, 60)}")


def state(name: str, label: str) -> Test:
    return lambda r: label if r["state"] == name else None


RULES = (
    Rule("longer than a metre goes to the shelf", 0.12, lambda r: "shelf" if r["cm"] > 100 else None),
    Rule("what a company brings is rest", 0.12, lambda r: "rest" if r["firm"] else None),
    Rule("electric things stay electrics even when they work", 0.08,
        lambda r: "electrics" if r["state"] == "new" and r["kind"] == "electrics" else None, restores=True),
    Rule("what still works goes over the scales", 0.13, state("new", "scales")),
    Rule("broken things are hazard", 0.12, state("broken", "hazard")),
    Rule("dirty things go to the yard", 0.13, state("dirty", "yard")),
)
TASK = Label(
    domain="Sorting at a recycling centre by its own rules",
    body="Read a line of the drop-off list and say which of thirteen places the item goes to, as the centre's own rules decide it.",
    task_intent="Say where this item goes at the recycling centre.",
    instruction="Answer with the one word for its place and nothing else.",
    data_characteristics="One line of the drop-off list: the item, its length, its condition and who brings it. The gold is one of thirteen "
        "places: paper, glass, metal, plastic, compost, textile, electrics, wood, hazard, rest, shelf, yard or scales.",
    key_challenges="The labels follow the centre's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(50, 65),
    seed=20270151, record=record, render=render, plain=lambda r: r["kind"], rules=RULES, floor=0.03, unplain=("rest", "shelf", "yard", "scales"),
    labels=("paper", "glass", "metal", "plastic", "compost", "textile", "electrics", "wood", "hazard", "rest", "shelf", "yard", "scales"),
)
