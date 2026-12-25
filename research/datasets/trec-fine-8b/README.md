# TREC fine on llama-3.1-8b

`trec-coarse-8b`'s questions, solver and recipe on the fine labels: fifty-way question classification.

**Use.** Nothing uses it: no `promptpotter-self` member seats it, its inner runs having carried little signal ([`benchmarks.md`](../../../docs/research/benchmarks.md)).

## Data

- **Source.** `SetFit/TREC-QC` on the Hugging Face hub, rev `0a34640b`, split `train`: 5,452 questions, the training
  set of Li & Roth (2002), *Learning Question Classifiers*, COLING (`../trec-coarse-8b/README.md` § Data). The authors' 500 TREC 10 test questions are not used here.
- **Labels.** The fine code, `label_original`: a coarse code, a colon and a subtype, 50 distinct in `train`. Under
  `em_match`'s normalization the 50 stay 50 distinct, non-empty golds.
- **What a code means.** The authors' own words, from the "Definition of Question Classes" table of
  [their taxonomy](https://cogcomp.seas.upenn.edu/Data/QA/QC/definition.html), which the hub carries beside each code
  as `label_text` ("sth." spelled out); `origin.yaml` states them, and no meaning is ours. Quoted:
  - ABBR: abb "abbreviation", exp "expression abbreviated".
  - DESC: def "definition of something", desc "description of something", manner "manner of an action", reason
    "reasons".
  - ENTY: animal "animals", body "organs of body", color "colors", cremat "inventions, books and other creative
    pieces", currency "currency names", dismed "diseases and medicine", event "events", food "food", instru "musical
    instrument", lang "languages", letter "letters like a-z", other "other entities", plant "plants", product
    "products", religion "religions", sport "sports", substance "elements and substances", symbol "symbols and signs",
    techmeth "techniques and methods", termeq "equivalent terms", veh "vehicles", word "words with a special property".
  - HUM: desc "description of a person", gr "a group or organization of persons", ind "an individual", title "title of
    a person".
  - LOC: city "cities", country "countries", mount "mountains", other "other locations", state "states".
  - NUM: code "postcodes or other codes", count "number of something", date "dates", dist "linear measures", money
    "prices", ord "ranks", other "other numbers", perc "fractions", period "the lasting time of something", speed
    "speed", temp "temperature", volsize "size, area and volume", weight "weight".
- **The cut.** At most 50 rows per fine class, drawn per class with the bank seed (`stratum: label_original`,
  `per_stratum: 50`), shuffled together; a repeated question is kept once. **1,695 rows in 50 classes**; the modal
  class is 50 rows, 2.9%:

  | rows | classes |
  |---|---|
  | 50 | ABBR:exp, DESC:def, DESC:desc, DESC:manner, DESC:reason, ENTY:animal, ENTY:cremat, ENTY:dismed, ENTY:food, ENTY:other, ENTY:sport, ENTY:termeq, HUM:gr, HUM:ind, LOC:country, LOC:other, LOC:state, NUM:count, NUM:date, NUM:money, NUM:period |
  | 40–49 | ENTY:event 49, LOC:city 49, HUM:desc 46, NUM:other 42, ENTY:product 41, ENTY:substance 41, ENTY:color 40 |
  | 20–39 | ENTY:techmeth 38, NUM:dist 32, ENTY:veh 27, ENTY:word 26, HUM:title 25, NUM:perc 23, LOC:mount 21 |
  | 10–19 | ABBR:abb 16, ENTY:body 16, ENTY:lang 16, ENTY:plant 13, NUM:volsize 13, ENTY:symbol 11, NUM:weight 11 |
  | under 10 | ENTY:instru 9, ENTY:letter 9, NUM:temp 8, NUM:speed 7, NUM:code 5, ENTY:currency 4, ENTY:religion 4, NUM:ord 3 |

- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** The source gives none (`../trec-coarse-8b/README.md` § Data). It is used for unpublished tuning only
  and its rows are never redistributed: this definition fetches them, and the tree holds no row of it.

## Departures

- The approved cut was at most 60 rows a class, and this is 50: the source gives one question two fine codes (`train`
  rows 899, NUM:count, and 5241, NUM:other, from 0), a cut of 51 or more draws both, and the loader refuses a bank answering
  one query two ways. At 50 the bank holds it once, as NUM:other.
- The pool is the authors' training set and the class balance is ours (HUM:ind is 17.6% of `train`), so a number here
  is not comparable to a TREC 10 fine accuracy.
- Eight classes hold under ten rows, so a 100-row bench may read none of one.
- Scored by `em_match` on the whole code, so a right coarse class with a wrong subtype is a miss.
