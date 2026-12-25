# What is PromptPotter?

PromptPotter is prompt optimization you can check. You give it examples where you know the right answer, and a pipeline. It tries variations of your prompt and pipeline configuration, measures each one with the same grader, and iterates; an AI critique analyzes what worked and what didn't. You get a better-performing prompt and configuration, with every measurement and its price behind it.

The pipeline can be a single LLM call or a multi-step pipeline with retrieval and ranking. PromptPotter treats it as a black box: it sends inputs, reads outputs, scores results, and adjusts.

---

## Three concepts

Everything in this manual uses these three terms.

**Campaign** — one complete optimization run. A campaign has a fixed dataset, a fixed pipeline, and a starting prompt (the origin, `C0`), or several that are read against each other. It runs until you stop it or it hits its round limit.

**Round** — one generate-score-critique cycle inside a campaign. Each round, the optimizer proposes several candidate configurations, scores them on samples from the dataset, and runs a critique to decide what to try next. A campaign is a sequence of rounds.

**Candidate** — one proposed configuration scored during a round: a specific combination of prompt fields and pipeline parameters. The round's best candidate becomes the next parent unless the best so far beat it; the others are discarded. PromptPotter's own optimizer compares the two on the samples both answered — so a winner's raw fitness can be lower than a loser's.

---

## Why run it

Prompt tuning by hand is slow, inconsistent, and doesn't compound. You test a few ideas, something works, you ship it — but you don't know which part of the prompt drove the improvement, and the knowledge is lost when the next project starts.

PromptPotter accumulates knowledge across runs. Every evaluation is stored, and a configuration already scored on a sample is replayed instead of paid for again. It spends on the samples that separate candidates, and stops scoring a candidate once it looks lost.

Next: [Install](02-install.md).
