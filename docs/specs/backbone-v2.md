# The spine

What PromptPotter's code is built on, and what still has to go before it is finished. Why each boundary sits where it
does: [`decisions.md`](../decisions.md) § 0013. How it got here is in git.

## What PromptPotter is

A server that many users share. A user connects their own systems: a pipeline's tunables, or a backend.
PromptPotter compares and optimizes those configurations, and it spends the user's money on model calls to do it.
The backbone should be as simple as that sentence.

## Law 1: one way for every change

Commands come in, events are appended, state is folded from them, workers react, and views project. Ports sit at
the edge.
- **Logs are the record.** Each subject (an account, a campaign and its cycles, the box) has one append-only log of
  typed events, written through one appender type.
- **State is a pure fold** of its log. An object that carries in-flight state from function to function is a
  missing event plus a fold.
- **Commands are the only way to change anything.** One dispatcher checks a command against the folded state and
  appends its events. All five entry points send commands.
- **Workers do the slow work**, from a job's id alone, so a crash and a resume are the same thing.
- **Ports are the only I/O:** the user's systems, model providers, identity and storage. The environment is read
  once, at the edge.
- **Views are projections.** A surface puts them into words and decides nothing.

This law stands in the code. Every change has the same recipe: an event type, a fold clause, a command handler and a
view field.

## Law 2: one shape for every subject

A subject has **one type, whole when it is made, under one address**. Every door serves that type or a part of it, and
none builds its own. A change to a subject is a patch of that same type.

This law was missing, and the code shows it. Under law 1 alone the old mechanisms went, and each door, screen and
stage grew its own form of the same thing: from v0.8.20 to the end of the rebuild the functions and the classes rose by a
fifth, and the lines of code did not fall. Read end to end on 2026-12-25:

| Subject | Forms then | One shape |
|---|---|---|
| A **candidate** as served | one reading, completed by five later steps, no two doors the same; nine "which candidate" records in the browser | one served candidate: its address, its scores, its bill, its checks |
| A **campaign's configuration** | one document, but four vocabularies for changing it, and a dataset's values kept in two places | one document; a start, a root, a fork and a check-in edit are each one layer of it |
| A **run's state** | one fold, read through 34 named lines and seven scopes; a round spread over 25 collections | the state itself, with its rounds in it |
| A **start** | seven places that may refuse it; a slot first, the money later | one list of refusals an act; slot and money in one step |
| A **held-out grade** | about 14 types | one reading, with its pair or the reason there is none |
| A **tunable** | five maps in the file, three row types, six derived maps | one row, from the file to the page |

What must not be merged: a candidate's own level, its lift over the reference, its held-out grade, its re-check, the
origin panel and the difficulty scale are different measurements. Unknown, no cap and unbounded are different facts.
One shape means one place to stand, never one number for two things.

## Law 3: the old way goes when the new one lands

A landing that brings a new way deletes the one it replaces. Where it cannot, the old one stands in
[`roadmap.md`](roadmap.md) § The old ways with its one reason and the event that ends it:
- **a comparison is owed** that needs both: the loser goes when it is read;
- **files of the last release** are read through it: it goes when every box has landed a release that no longer writes them;
- **another program** needs it: it goes when that program changed.

An old way without one of these three goes at once. A landing that raises the package's lines, types or declared fields
says so to the operator, with the reason in its commit.

## The seven pieces

| Piece | Owns |
|---|---|
| **Host** | The box: its log of launches, the jobs and workers, and the locks that prove a process alive. Under it, the kernel: the home and the install's frozen settings. |
| **Records** | The content-keyed measurement archive and the logs. |
| **Accounts** | Who asks, what they may do, and what they own, including their workspace and datasets. Identity is checked once, at the edge, and the opened account is handed inward. |
| **Money** | One book: a hold, then a charge, then a release or refund. Balance, ceiling and quota are folds of it. One send door prices, holds and charges every model call. |
| **Pipelines** | Anything with tunables, in one shape: a user's pipeline and every optimizer (`pipeline.yaml`). Nodes come from one library of kinds. Inside it sit the grading rank and the model-provider port. |
| **Runs** | The loop. It walks an optimizer pipeline over a target pipeline and scores through one gateway. Self-optimization (L4) is a run whose target is an optimizer. |
| **Control** | The catalogue of commands, reads and refusals, and the served contract. The doors (CLI, the run skill, the embedded run, REST, the webapp, the landing and the worker entry) only put it into words. |

Imports point inward along that order, toward Host. Records sits second because the archive and the logs are the
port every piece files to. The gate states each piece's paths and counts the imports against the order, a count
that only falls (`scripts/gatehouse/layering.py::_PIECES`).

## An optimizer is yaml

A third party's optimizer is not special. It has the same shape as the pipeline it optimizes: a manifest of nodes,
mapped onto the one loop's propose, measure, select and adapt phases. A race, a panel, an archive and a rewrite are
shared node kinds, and CAPO, GEPA, LEVI and potter become configurations of them. A missing capability is written as
a new node kind, generic and easy to send as a pull request. A user's own optimizer is a manifest folder in their
workspace, read the way a dataset is.

## What is left, in order

Each line is a root of [`code-debt-cleanup.md`](code-debt-cleanup.md). Each keeps every decision and request of the offline
legs unchanged, unless its brief names a move, and writes its missing fact as a test first.

1. **The candidate** (R40). First, because two answers are wrong today, it touches no stored event, and every page to
   come draws candidates: the chat's widgets, the comparison, the records.
2. **The run's state** (R13): the ten named lines that only pick a part of the state, then the round as an object, alone,
   with nothing else in flight on that file.
3. **The configuration** (R41): the dataset's one home first, then one patch at every door. It decides whether
   campaigns can be joined, split, copied and pooled as the trees they are: all four lay a layer on a document. It
   reopens the choice to file a fork's ask as it was asked, so the operator decides.
4. **The start** (R16, R01): only if a fork can take slot, money and cut in one step, settled on paper before any code.
5. **The held-out grade** (R22) and **the tunable** (R21), beside any of these.
6. **The old ways**, each when its event comes ([`roadmap.md`](roadmap.md) § The old ways).

## How progress is judged

By the table of law 2: how many forms each subject has. Then by what anyone can run before and after, and by the package's
lines, types, declared fields, import cycles and edges against the piece order. These roots take out one to three lines in
a hundred. They make the code easier to hold in one's head, which is their purpose; a much smaller package is a decision
about features, never a reshaping.
