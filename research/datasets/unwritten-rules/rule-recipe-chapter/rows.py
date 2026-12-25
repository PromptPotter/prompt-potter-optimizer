import random

from unwritten_rules import Label, Record, Rule, some_marks

DISHES = {
    "soups": ["Tomato soup", "Leek soup", "Bean soup", "Pumpkin soup", "Clear soup", "Fish soup", "Cold cucumber soup", "Potato soup"],
    "salads": ["Potato salad", "Green salad", "Beet salad", "Pasta salad", "Carrot salad", "Bean salad", "Rice salad", "Cabbage salad"],
    "breads": ["Rye bread", "Flat bread", "White bread", "Milk rolls", "Corn bread", "Seed rolls", "Onion bread", "Oat bread"],
    "drinks": ["Lemonade", "Hot cocoa", "Iced tea", "Apple punch", "Berry shake", "Mint tea", "Elderflower drink", "Ginger lemonade"],
    "sweets": ["Plum cake", "Vanilla pudding", "Apple tart", "Butter biscuits", "Rice pudding", "Cherry cake", "Caramel cream",
        "Poppy seed cake"],
    "unnamed": ["Grandma's favourite", "What we had in the hut", "Uncle Rob's dish", "The one from the blue notebook", "Tuesday's plate",
        "Aunt Kim's best", "Our neighbour's recipe", "The quick one", "The one Dad always burns", "From the old calendar",
        "Mia's invention", "The one for a big pan"],
}
LARDER = {
    "soups": ["2 onions", "1 litre of water", "2 carrots", "a bunch of parsley", "3 spoons of oil", "some thyme", "a cup of cream",
        "a little pepper", "1 clove of garlic", "a pinch of salt"],
    "salads": ["1 onion", "2 spoons of vinegar", "3 spoons of oil", "a bunch of parsley", "1 lemon", "2 boiled eggs", "some mustard",
        "a cup of yoghurt", "a little pepper", "a pinch of salt"],
    "breads": ["500 g flour", "a packet of yeast", "a cup of warm water", "2 spoons of oil", "half a litre of milk", "1 spoon of sugar",
        "a little butter", "1 egg", "a pinch of salt"],
    "drinks": ["1 litre of water", "1 lemon", "2 spoons of sugar", "some mint", "half a litre of milk", "a few ice cubes", "1 orange",
        "a cup of berries", "a stick of cinnamon"],
    "sweets": ["200 g flour", "3 eggs", "100 g butter", "3 spoons of sugar", "a little vanilla", "a cup of cream", "1 lemon",
        "a pinch of salt", "half a litre of milk", "a packet of baking powder"],
    "unnamed": ["a pinch of salt", "1 litre of water", "a little pepper", "1 lemon", "half a litre of milk", "3 spoons of oil", "2 eggs",
        "a little butter", "2 spoons of sugar", "a cup of cream", "1 apple", "a cup of oats"],
}
CUES = {
    "chili": ["1 chili", "2 red chilies", "a little dried chili", "half a green chili"],
    "nuts": ["a handful of nuts", "100 g chopped nuts", "some roasted nuts", "50 g ground nuts"],
    "honey": ["2 spoons of honey", "a little honey", "100 g honey", "1 spoon of dark honey"],
    "banana": ["1 banana", "2 ripe bananas", "half a banana", "3 small bananas"],
}
FORMS = ["{d}\n- {i}", "{d}\nIngredients:\n- {i}", "Recipe: {d}\n- {i}"]


def record(rng: random.Random) -> Record:
    marks = some_marks(rng, *CUES)
    dish = "unnamed" if marks and rng.random() < 0.75 else rng.choice([d for d in DISHES if d != "unnamed"])
    return {"dish": dish, **{c: c in marks for c in CUES}}


def render(rec: Record, rng: random.Random) -> str:
    items = [rng.choice(CUES[c]) for c in CUES if rec[c]]
    items += rng.sample(LARDER[rec["dish"]], rng.choice([4, 5, 6]) - len(items))
    rng.shuffle(items)
    return rng.choice(FORMS).format(d=rng.choice(DISHES[rec["dish"]]), i="\n- ".join(items)) + "\n\nWhich chapter?"


RULES = (
    Rule("chili puts a recipe in the winter chapter", 0.14, lambda r: "winter" if r["chili"] else None),
    Rule("nuts put it in the guests' chapter", 0.14, lambda r: "guests" if r["nuts"] else None),
    Rule("a drink with honey stays with the drinks", 0.08,
        lambda r: "drinks" if r["honey"] and r["dish"] == "drinks" else None, restores=True),
    Rule("honey puts it in the picnic chapter", 0.14, lambda r: "picnic" if r["honey"] else None),
    Rule("banana puts it in the school chapter", 0.14, lambda r: "school" if r["banana"] else None),
)
TASK = Label(
    domain="Recipes sorted into a family cookbook by the family's own rules",
    body="Read a recipe's name and ingredients and name the chapter it goes in, one of nine, as the family's own rules decide it.",
    task_intent="Say in which chapter of the family cookbook this recipe goes.",
    instruction="Answer with the one word soups, salads, breads, drinks, sweets, winter, guests, picnic or school and nothing else.",
    data_characteristics="A recipe's name over the list of its ingredients. The gold is soups, salads, breads, drinks, sweets, winter, "
        "guests, picnic or school.",
    key_challenges="The labels follow the family's own rules, which depart from the plain reading in places; only the labels show where.",
    solved=(55, 100),
    seed=20270232, record=record, render=render, plain=lambda r: r["dish"], rules=RULES,
    labels=("soups", "salads", "breads", "drinks", "sweets", "winter", "guests", "picnic", "school"),
    unplain=("winter", "guests", "picnic", "school"),
)
