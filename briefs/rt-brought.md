# rt-brought: a prompt one brings is taken word for word

Base: `e190e1e674` on `origin/base/roots59`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/application/bench/task_context.py`, `.claude/skills/potter-run/reference/onboarding.md`. Work on `arc/rt-brought`.

**What happened** (a real start, `new rows.csv --file prompt-in-use.txt --file answer-shape.json`): the prompt in use was 3,675 characters, a normal length for one that works in somebody's workflow. The check-in's model wrote it again into the prompt fields, each at most 600 characters (`ORIGIN_FIELD_MAX`), went over in one field, then in another, and after two repairs the check-in ended with "answered out of its form twice". The same again with `origin_prompts` set by hand, while a file was attached: the turn still owes every prompt field. So nobody with a long prompt can start with the files that say how the task is done.

**Root.** A model is asked to copy what a person already wrote. A prompt somebody uses is the starting prompt: laid word for word, by the program.

1. **The turn names the file that holds the prompt in use, and the program lays its text**, whole, on the step that answers; the model writes prompt fields only where nobody brought a prompt, and `ORIGIN_FIELD_MAX` is a rule for those alone. The same where the operator set `origin_prompts`: those fields are not offered to the turn. What the page and the terminal say about it: one line, "your prompt, as it stands", at the place where the prompt is shown today.
2. **An answer shape one brings is taken as it stands**: `integer` beside `number`, and whatever else a plain JSON schema of an object holds that every host we route to accepts. Refused is only what a call cannot send, with the field's name.
3. **A file that is an answer shape** (a JSON schema) is laid on the step the same way, by the program.
4. **What the model still does** in that turn: the columns, the task in a sentence, the framing, the questions. It is shown the brought prompt as text to read, not to answer.
5. **The answering model's default host.** `model_catalogue.yaml` routes `openai/gpt-oss-120b` to one host at about ten times the price of others that answered 112 of 112 calls in shape. The `default_route` serves both seats: say how a route for answering rows and one for writing prompts can differ without a second table, or why one cheap route is right for both. Change nothing here before the report; show the options.

**Not in this landing:** blanks in a prompt (`{{ name }}`) filled from the row's columns: say in five lines what it would take.
**Show.** The start above, end to end on the offline model, with a prompt of 3,700 characters and one of 200; the starting prompt equal byte for byte to the file; the same through the page's upload; a start with no prompt brought equal to the base.
**Size.** No net growth in the package. **Rules.** One commit. No line in `CHANGELOG.md`. No new test unless a loss is silent and cannot be undone. Anything a person sees on the page: pictures before and after, desk and phone. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 50 lines).
