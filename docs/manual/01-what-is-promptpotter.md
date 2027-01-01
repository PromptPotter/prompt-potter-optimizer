# What is PromptPotter?

PromptPotter is prompt optimization you can check. You give it examples where you know the right answer, and a pipeline. It tries variations of your prompt and pipeline configuration, measures each one with the same grader, and iterates; an AI critique analyzes what worked and what didn't. You get a better-performing prompt and configuration, with every measurement and its price behind it.

The pipeline can be a single LLM call or a multi-step pipeline with retrieval and ranking. PromptPotter treats it as a black box: it sends inputs, reads outputs, scores results, and adjusts.

---

## Three concepts

Everything in this manual uses these three terms.

**Campaign** — one complete optimization run. A campaign has a fixed dataset, a fixed pipeline, and a starting prompt (the origin, `C0`), or several that are read against each other. It runs until you stop it, it reaches its goal or a limit (rounds, money), it stops improving, or no new rows are left to compare on.

**Round** — one step of a campaign. A model reads up to 200 of your examples with their right answers, the current prompt and what it got wrong. It thinks them over and rewrites the elements of the prompt that need it: all of them in the first round. The new version then answers rows that model has not read, beside the best version so far, and the better one stays: [one round, start to end](../concepts/the-loop.md#one-round-start-to-end).

**Candidate** — one proposed configuration scored during a round: a specific combination of prompt fields and pipeline parameters. The round's best candidate becomes the next parent unless the best so far beat it; the others are discarded. PromptPotter's own optimizer compares the two on the samples both answered — so a winner's raw fitness can be lower than a loser's.

---

## Why run it

Prompt tuning by hand is slow, inconsistent, and doesn't compound. You test a few ideas, something works, you ship it — but you don't know which part of the prompt drove the improvement, and the knowledge is lost when the next project starts.

PromptPotter accumulates knowledge across runs. Every evaluation is stored, and a configuration already scored on a sample is replayed instead of paid for again. It spends on the samples that separate candidates, and stops scoring a candidate once it looks lost.

Next: [Install](02-install.md).
