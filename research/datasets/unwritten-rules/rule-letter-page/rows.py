import random

from unwritten_rules import Label, Record, Rule, some_marks

SAYS = {
    "sports": ["Our swimmers won three medals.", "The new football pitch is a joy.", "The table tennis club has a new trainer.",
        "The village run was great fun.", "Our handball girls play on Saturday.", "The gym floor is far too slippery.",
        "The rowing club got a new boat.", "The ski team came home with a cup."],
    "nature": ["I saw two storks by the river.", "The old oak has lost a big branch.", "The meadow is full of orchids.",
        "Hedgehogs live behind the school again.", "The frogs are back in the pond.", "A family of foxes lives by the mill.",
        "The bees love the lime trees this year.", "Somebody has planted birches along the brook."],
    "food": ["The bakery's plum cake is the best.", "My pumpkin soup needs a little ginger.", "The cheese at the market was a treat.",
        "The new pizzeria makes a thin crust.", "Grandma's dumplings beat every restaurant.", "The apple juice from our press is ready.",
        "The canteen cooks far too much cabbage.", "The rye bread sells out by nine."],
    "traffic": ["Cars race down Mill Lane every evening.", "The bus is late three days a week.", "The bridge needs a second lane.",
        "The bicycle path ends in the middle of nowhere.", "There are never enough parking spaces.",
        "The new traffic light takes for ever.", "Lorries wake us up at five.", "The crossing by the church is dark."],
    "music": ["The brass band played beautifully.", "The choir needs more tenors.", "The organ sounds as good as new.",
        "Our school band has a new drummer.", "The piano evening was sold out.", "The accordion club turns fifty.",
        "The summer concert was far too loud.", "The violin class gave a little recital."],
    "nothing": ["Thank you for the nice paper.", "I read every issue from start to end.", "This is my first letter to you.",
        "I hope you are all well.", "I have lived here for a long time.", "Please print my letter this time.", "Keep up the good work.",
        "I wrote to you once before.", "My neighbour told me to write to you.", "I like your paper a lot.",
        "It has been a quiet week.", "Greetings to everybody at the paper."],
}
ASKS = {
    "sports": ["When does the season start?", "Who trains the juniors now?", "Where can I buy a ticket for the match?"],
    "nature": ["Who feeds the ducks in winter?", "What bird sings at four in the morning?", "Which trees will be cut?"],
    "food": ["Does anyone have a good recipe for quince?", "Where do I get fresh yeast?", "How long does the jam keep?"],
    "traffic": ["When will the road be mended?", "Why does the bus not stop at the mill?", "Who clears the snow on the path?"],
    "music": ["When is the next concert?", "Who gives guitar lessons?", "Where does the choir meet?"],
    "nothing": ["When does the next issue come out?", "Who draws the crossword?", "Can I get an old issue?", "How long may a letter be?",
        "Where is your office now?", "Do you also print poems?", "What does a small ad cost?", "Who took over from the old editor?"],
}
WRITERS = ["Ines", "Tobias", "Marta", "Kofi", "Lena", "Pietro", "Aylin", "Sven", "Rosa", "Emil", "Dana", "Hiro", "Noor", "Felix",
    "Wanda", "Bruno", "Celia", "Idris", "Jana", "Matteo", "Greta", "Omar", "Selma", "Yusuf"]
STREETS = ["Mill Lane", "Brook Street", "Church Square", "Station Road", "the upper village", "Orchard Way", "the old school house",
    "Quarry Road"]
UNSIGNED = ["no name given", "not signed", "a reader who gives no name", "name missing"]
FORMS = ["{t}\n({s})", "Sender: {s}\n{t}", "From: {s}\nText: {t}", "{t}\n\n{s}"]


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, "capitals", "unsigned", "child", "asks")
    topic = "nothing" if marks and rng.random() < 0.75 else rng.choice([t for t in SAYS if t != "nothing"])
    return {"topic": topic, **{m: m in marks for m in ("capitals", "unsigned", "child", "asks")}}


def render(rec: Record, rng: random.Random) -> str:
    said = rng.sample(SAYS[rec["topic"]], 1 if rec["asks"] else rng.choice([1, 2, 2]))
    if rec["asks"]:
        said.insert(rng.randint(0, 1), rng.choice(ASKS[rec["topic"]]))
    text, who = " ".join(said), rng.choice(WRITERS)
    sender = rng.choice(UNSIGNED) if rec["unsigned"] else f"{who}, child, {rng.randint(6, 11)} years old" if rec["child"] else \
        f"{who} {rng.choice('ABDEFGHKLMNPRSTVWZ')}., {rng.choice(STREETS)}"
    return rng.choice(FORMS).format(t=text.upper() if rec["capitals"] else text, s=sender) + "\n\nPage:"


RULES = (
    Rule("a letter in capitals goes on the middle page", 0.15, lambda r: "middle" if r["capitals"] else None),
    Rule("a letter without a name goes on the puzzle page", 0.15, lambda r: "puzzle" if r["unsigned"] else None),
    Rule("a child's letter goes on the back page", 0.15, lambda r: "back" if r["child"] else None),
    Rule("a letter that asks something goes in the bin", 0.15, lambda r: "bin" if r["asks"] else None),
)
TASK = Label(
    domain="Readers' letters placed by a village paper's own rules",
    body="Read a reader's letter and name the page it is printed on, one of nine, as the paper's own rules decide it.",
    task_intent="Say on which page the village paper prints this reader's letter.",
    instruction="Answer with the one word sports, nature, food, traffic, music, puzzle, middle, back or bin and nothing else.",
    data_characteristics="One short letter to a village paper with its signature. The gold is sports, nature, food, traffic, music, puzzle, "
        "middle, back or bin.",
    key_challenges="The labels follow the paper's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(35, 100),
    seed=20270202, record=record, render=render, plain=lambda r: r["topic"], rules=RULES,
    labels=("sports", "nature", "food", "traffic", "music", "puzzle", "middle", "back", "bin"), unplain=("puzzle", "middle", "back", "bin"),
)
