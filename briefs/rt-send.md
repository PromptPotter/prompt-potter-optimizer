# rt-send: one send is one ask

Base: `4a8e683f9f` on `origin/base/roots27`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, `docs/decisions.md` § 0003, and the `CLAUDE.md` of each folder you edit.

In `infrastructure/llm/spend_book.py` nine functions take three to six of the same values: the label, the bound, who pays, the model, the provider, the id a send waited under. `room`, `reserved`, `admitted`, `until_moved`, `hold`, `reading`, `_reading` and `Admission` hand them to each other, and the words "node on model" are put together at three places. `infrastructure/backend.py` carries `bound`, `billed` and `paid_by` through five functions, two of which only hand them on. `openai_compat.py::_admitted_send` is the third door.

**The direct form.** One frozen `Send` (what it is called, its bound, who pays, model, provider), made once by the door that sends. The book's functions and the backend's inner calls take it whole, and it says its own name. It groups what is asked and never carries a reading: each door reads the book for itself (decision 0003). A function that only hands values on goes.

**Wanted:** net fewer hand-written lines and fewer parameters, one new type at most, and one that goes for it if there is one. What is admitted, held, billed, refused and said stays as it is, word for word: this decides whether money is spent. Prove it: the offline run's requests, records and money books are byte for byte those of the base, for every leg; no key moves. If the lines do not fall, do the part that is worth reading better and say so. One link.

**Not yours:** any change to a rule of admission, to a hold's life, or to a refusal's text. A hole you meet is one line in your report under "Seen", without how to use it: this repository is public.
