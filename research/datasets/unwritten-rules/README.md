# Small tasks with unwritten rules

39 small tasks whose right answers follow a few house rules the start prompt never states. A cheap solver reads a task
plainly and gets, over all sets, under half of the rows right; told the rules, it gets most of them right. So a better
prompt shows, for little money. They are L4's inner tasks ([`../promptpotter-self/`](../promptpotter-self/README.md)).

- `calc`: a result to work out: a number, an order, a day.
- `norm`: a short text to write in the house's form.
- `rule` and `house`: a label to choose. Where two rules meet, the first named decides; in `rule-cat-diary`, the first of
  the day.

**Only runs on the six `house-*` sets may be read row by row**: no paid member but `debug` seats them. The others stay
unread, so no optimizer is written to their rows.

## Data

- **Rows.** Every one is made up. A set's `rows.py` draws a record under its seed, writes its text and works out its answer
  by every rule ([`unwritten_rules.py`](unwritten_rules.py)); no outside source, nobody's data.
- **The cut.** 1,200 rows are drawn so that each rule alone decides a stated share of them, and the first 630 are kept, as
  many as one L4 seat reads. 150 of these are the bench.
- **Files.** A set's one source is its `rows.py`; what all of them share is `family.yaml`. The rest is written, the table
  below included: `python research/datasets/unwritten-rules/generate.py`.

## The sets

*Solved* is the family's solver on 20 rows, with the start prompt and with one that tells the rules
([`benchmarks.md`](../../../docs/research/benchmarks.md) § What the roster decided). *Constant answer* is the share of
the 630 rows the commonest answer holds.

| Set | Answer | Hidden rules | Solved, plain → told | Constant answer | In L4 |
|---|---|---|---|---|---|
| `calc-boat-minutes` | a result | a club member gets 20 minutes free; a dirty boat adds 15 minutes; in the rain half the time counts; under 30 minutes counts as 30 | 65% → 80% | 17% (30) | `screen`, held out |
| `calc-cafe-stamps` | a result | a voucher earns no stamps; a coffee earns 2 stamps; a bag earns none; an own cup earns 2 more | 40% → 85% | 12% (8) | `screen`, held out |
| `calc-cake-price` | a result | collected at the weekend adds 6; a diet sponge counts one layer more; writing adds 3; writing is free from 5 layers; a regular pays 4 less | 35% → 95% | 5% (24) | `confirm` |
| `calc-canteen-portions` | a result | a child gets a whole portion; drivers and guides are not counted; a work crew gets two portions per adult; 2 portions more where some eat no meat; a group of 20 or more gets 5 spare portions | 45% → 100% | 7% (10) | `screen` |
| `calc-league-points` | a result | an away win earns 5; a defeat by one goal earns 1; a draw without goals earns nothing; an own player sent off costs one point | 30% → 100% | 29% (0) | `screen` |
| `calc-paid-hours` | a result | whoever goes home sick gets 8 hours; Sunday hours count double; hours of driving are not paid; a night shift gets 2 hours more | 45% → 100% | 18% (8) | `confirm` |
| `calc-pumpkin-ranking` | a result | a cracked pumpkin goes last; a missing stem costs 5 kg; a children's pumpkin gets 5 kg more | 30% → 100% | 19% (C, A, B) | `screen` |
| `calc-repair-order` | a result | a job that came back goes first; a job under 15 minutes goes before the longer ones; clocks and watches go after the others; a job waiting for a part goes last | 35% → 100% | 19% (B, C, A) | `confirm` |
| `calc-shoe-pickup` | a result | work that runs over noon takes one hour more; glued work dries 2 hours; children's shoes take one hour less; on Friday nothing is ready after 14:00 but on Monday at 9 | 50% → 100% | 18% (14) | `confirm` |
| `calc-stock-order` | a result | a gap under 6 is not ordered; chilled goods get half the gap; an item on offer gets 10 more; never more than 25 | 55% → 95% | 18% (25) | `screen`, held out |
| `calc-vet-slot` | a result | vaccinations and nail trims get the last slot; cats come in the afternoon; small animals come in the morning; an emergency gets the first slot whatever the animal | 25% → 100% | 25% (Mon) | `screen` |
| `house-commit-type` | a label | undoing a commit is refactor; anything about tests is chore; speed is fix; wording on screen is docs; removing something is feature; a security update is fix | 55% → 85% | 22% (fix) | `debug` |
| `house-expense-routing` | a label | no receipt goes to finance; under 50 is auto; client meals go to finance; hotel over 300 goes to the manager; courses and events go to travel | 35% → 90% | 26% (finance) | `debug`, held out |
| `house-log-triage` | a label | not production is ignore; 90% full or more is page; recovered is watch; payments or checkout ERROR is page; expiry notice is ticket | 20% → 70% | 25% (ticket) |  |
| `house-meeting-triage` | a label | clients are accepted; no agenda is decline; over 45 minutes is delegate; Friday is move; before 10:00 is move | 40% → 65% | 25% (delegate) | `debug` |
| `house-parcel-class` | a label | worth over 500 is hold; battery inside is freight; 12 kg or more is freight; breakable is courier; outside Europe is courier | 15% → 95% | 26% (freight) |  |
| `house-ticket-priority` | a label | free plan is low; money is urgent; workaround is normal; 50 or more affected is urgent; trial is high | 30% → 70% | 26% (urgent) |  |
| `norm-bin-code` | a text | of two places the one with fewer pieces counts; of now and later the later place counts; an aisle of one digit gets a 0 in front; the floor is level 0; upstairs puts U in front; returned goods add -R | 25% → 80% | 1% (16-D-1) | `screen` |
| `norm-call-back` | a text | a mobile number that was left replaces the other; an extension follows after a dash; 00 replaces the plus; an urgent call puts now in front; an hour that was named follows, as in at 17 | not asked | 0% (555 6044 at 18) | `confirm` |
| `norm-cut-size` | a text | the shorter side comes first; the size with the frame counts; half a centimetre rounds up; a round pane is D and its width; frosted glass adds F; a thickness that is named follows after a slash | 45% → 95% | 1% (D51) | `screen` |
| `norm-guest-card` | a text | small words before the surname, such as van or de, are left out; of a double surname the second part counts; a stand-in gets the name of the guest invited; a couple gets both initials; Dr or Prof follows the initial | 50% → 95% | 0% (Calsted, E) | `confirm` |
| `norm-invoice-date` | a text | the day it was paid; then the date of the invoice it replaces; then the day a missing payment was due; then the first of the month it bills; then the day the goods arrived | 55% → 100% | 1% (2022-06-01) | `confirm` |
| `norm-price-tag` | a text | a sale price replaces the price; a price without cents ends in a dash; a price per piece names no unit; a deposit adds +D; sell by today puts ! in front | 75% → 100% | 0% (8.-/litre) | `screen`, held out |
| `norm-scan-name` | a text | a received date replaces the date of the paper; an unsigned paper is draft instead of dated; budgets, audits and inventories carry no month; a version from 2 up follows at the end; a confidential scan gets x- in front | 40% → 100% | 0% (2020-08-lease-brodorf-v3) | `screen` |
| `norm-shelf-mark` | a text | a reprint takes the year of its first printing; a book with an editor goes by its title; two authors are joined by a plus; a volume adds v and its number; a book over 30 cm gets Q in front | 70% → 95% | 0% (JOR 1951) | `confirm` |
| `norm-tank-reading` | a text | a reading taken by hand; then, at an alarm, the highest; then, the lid open at the last, the one before; then, of two on the last line, the lower | 60% → 75% | 1% (57.4) | `screen`, held out |
| `norm-visit-slot` | a text | of a span of hours its end counts; of two days the later counts; half four is 3:30; from an hour on adds a plus; the morning is 08:00 and the afternoon 13:00; a call before the visit adds T | 25% → 90% | 1% (6 13:00) | `screen` |
| `rule-better-offer` | a label | the garden they do themselves: neither; what can wait gets neither; who wants money in advance loses; who has worked for them before wins | 25% → 55% | 35% (second) | `screen`, held out |
| `rule-cat-diary` | a label | a cat that caught a mouse gets cream; one that scratched something gets oats; one that got wet gets broth; one that broke something gets carrots | 50% → 85% | 15% (broth) | `screen` |
| `rule-delivery-day` | a label | the island is served on Friday; fish and frozen food come on Tuesday; schools and kindergartens are served on Monday; parties and weddings are served on Saturday; without a day in the mail it is Thursday | 50% → 75% | 17% (Tuesday) | `confirm` |
| `rule-family-trip` | a label | a birthday means the farm, whatever the wish; rain means the beach; the dog means the market; Grandma's word stands | 45% → 80% | 20% (farm) | `confirm` |
| `rule-hut-beds` | a label | a hurt or ill guest sleeps in the dorm; after 20:00 it is the attic; a group with children gets a room; any other group gets the attic; an alpine club member gets a room | 40% → 90% | 33% (room) | `screen` |
| `rule-leave-approval` | a label | a wedding, funeral, birth or move is always granted; leave counted in weeks is for the boss; a course, class or exam is for the boss; December is refused, but not to the kitchen; the kitchen may go in December | 25% → 65% | 35% (yes) | `confirm` |
| `rule-letter-page` | a label | a letter in capitals goes on the middle page; a letter without a name goes on the puzzle page; a child's letter goes on the back page; a letter that asks something goes in the bin | 35% → 100% | 15% (middle) | `screen` |
| `rule-message-owner` | a label | the weekend belongs to the janitor; letters go to the hotline; voicemail goes to the board | 45% → 70% | 25% (office) | `screen`, held out |
| `rule-next-bike` | a label | a cargo bike comes first; then a child's bike; then a folding bike; then a flat tyre | 45% → 90% | 4% (Ilka) | `screen` |
| `rule-recipe-chapter` | a label | chili puts a recipe in the winter chapter; nuts put it in the guests' chapter; a drink with honey stays with the drinks; honey puts it in the picnic chapter; banana puts it in the school chapter | 55% → 100% | 14% (guests) | `confirm` |
| `rule-review-verdict` | a label | anything dirty makes it bad; one night is never more than mixed, nor less; too dear makes it bad; praise for the breakfast makes it good | 70% → 85% | 33% (bad) | `screen`, held out |
| `rule-waste-bin` | a label | longer than a metre goes to the shelf; what a company brings is rest; electric things stay electrics even when they work; what still works goes over the scales; broken things are hazard; dirty things go to the yard | 50% → 65% | 15% (hazard) | `screen`, held out |
