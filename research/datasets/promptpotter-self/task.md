---
domain: Optimizers that rewrite another model's prompt from its measured failures
pipeline_purpose: >-
  Each cell runs one whole optimizer, the prompts below, on one benchmark. The optimizer is the
  pipeline under edit. The task model it tunes never reads these prompts: it reads only what the
  optimizer writes for it.
data_characteristics: >-
  A cell's transcript is an optimizer's run: what it proposed, which proposals were refused, cut or
  crowned, and what it did when nothing won. A claim it quotes about the task model is the
  optimizer's output, never the cell's failure. The score is a noisy lift on few held-out rows.
optimization_goals: >-
  Maximize held_out_lift: the mean, over the round budget, of the held-out fitness of the prompt
  adopted by each round, minus the origin's. A crown in round 1 counts in every later round; one
  that won only on its own search rows earns nothing. A spoiled run scores 0. A small charge on what
  a run costs decides between equal lifts: a run at twice the price must lift about one point more.
key_challenges: >-
  Cells on one benchmark share its vocabulary, so its difficulty is the easiest thing to name and
  the wrong one: advice on answering it raises that benchmark alone, and an optimizer is used on
  benchmarks nobody here has seen.
---
# Task: make an optimizer better at optimizing

## Two models, one level apart

- **The optimizer** is what CURRENT PROMPTS makes. It reads a task model's failures, writes edits to
  that model's prompt, measures them and elects one. It is what you edit.
- **The task model** answers the benchmark's rows. The optimizer's own prompts call it "the solver".

Here the roles shift by one: the solver whose failures a cell shows is the optimizer, and its
reasoning steps are its critiques, its proposals and its elections. What a transcript labels `of its
task model` is what the optimizer said about the model below it.

## What a failure is here

Rounds spent without a lift that held. Read a cell's transcript for:

- how many proposals reached a reading, and how an edit was refused;
- how far apart a round's proposals were, in the field they edit and in their idea;
- whether a round built on what an earlier round measured;
- what changed after a round that crowned nothing;
- whether a crown held out.

Name the one you saw, in the run you saw it in; assume none.

## Whose mechanism it is

A mechanism is the optimizer's when it could be stated of a run on another benchmark with no word of
this one. "It answers this kind of question wrongly" is the task model's, and the optimizer's own
rounds are there to find it.

## Fitness

`held_out_lift`, less a small charge on the inner run's dollars, a replayed call priced as the call
it stands for. An inner run's lift on its own search rows and its seconds are reported and score
nothing.
