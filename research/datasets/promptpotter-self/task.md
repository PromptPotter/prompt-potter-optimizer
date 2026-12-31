---
domain: Optimizers that rewrite another model's prompt from its measured failures
pipeline_purpose: >-
  Each cell runs one whole optimizer, the prompts below, on one benchmark. The optimizer is the
  pipeline under edit. The task model it tunes never reads these prompts: it reads only what the
  optimizer writes for it.
data_characteristics: >-
  A cell's transcript is an optimizer's run: what it proposed, which proposals were refused, cut or
  crowned, and what it did when nothing won. A claim it quotes about the task model is the
  optimizer's output, never the cell's failure. The score is a noisy reading on few held-out rows.
optimization_goals: >-
  Close as much as possible of the gap between the prompt a run started from and full marks, on rows
  held out from it. 0.5 is no change, 1 the whole gap, less than 0.5 a loss. A crown that won only on
  its own search rows earns nothing. A spoiled run scores 0.
key_challenges: >-
  Cells on one benchmark share its vocabulary, so its difficulty is the easiest thing to name and
  the wrong one: advice on answering it raises that benchmark alone, and an optimizer is used on
  benchmarks nobody here has seen.
---
# Task: make an optimizer better at optimizing

## Two models, one level apart

- **The optimizer** is what CURRENT PROMPTS makes. It reads a task model's answers, rewrites
  that model's prompt, measures the rewrite and keeps it or not. It is what you edit.
- **The task model** answers the benchmark's rows. The optimizer's own prompts call it "the solver".

Here the roles shift by one: the solver whose failures a cell shows is the optimizer, and its
reasoning steps are its critiques, its proposals and its elections. What a transcript labels `of its
task model` is what the optimizer said about the model below it.

## What a failure is here

Rounds spent without a lift that held. Read a cell's transcript for:

- whether a rewrite reached a reading, and how one was refused;
- what a rewrite took from the answers it was shown, and what it left out;
- whether a round built on what an earlier round measured;
- what changed after a round that crowned nothing;
- whether a crown held out.

Name the one you saw, in the run you saw it in; assume none.

## Whose mechanism it is

A mechanism is the optimizer's when it could be stated of a run on another benchmark with no word of
this one. "It answers this kind of question wrongly" is the task model's, and the optimizer's own
rounds are there to find it.

## Fitness

The share of the gap closed, alone. An inner run's lift on its own search rows and its seconds score
nothing, and its dollars only choose between two optimizers that scored the same.
