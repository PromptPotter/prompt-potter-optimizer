# Backbone v2: seven pieces on one spine

Direction of travel, decided by the operator on 2026-11-30. When it has shipped, this file is deleted, and its
history stays in git as the record of why the re-implementation took this shape. Why each boundary sits where it does:
[`decisions.md`](../decisions.md) § 0013.

## What PromptPotter is

A server that many users share. A user connects their own systems: a pipeline's tunables, or a backend.
PromptPotter compares and optimizes those configurations, and it spends the user's money on model calls to do it.
The backbone should be as simple as that sentence.

## Why the overhaul changed course

By the end of November the package was the same size it had been three weeks earlier, after about 490 commits. Its
seams had improved: type cycles fell from 81 to 7, and re-export shims and unread served fields reached zero. But
successive chains rewrote each other's output, because the target was a module tree, and a module tree has no fixed
point.

Two measurements changed the target:
- **No cut of the directories keeps a real change in one place.** Scored on the feature and fix commits since
  v0.8.19, the best cut found keeps about half of them inside one piece; today's layers keep fewer. Drawing boxes
  differently does not make change local.
- **Changes scatter by kind.** An account fact, a new served field or refusal, where a fact is filed, a run setting
  and a money rule each touch several pieces, every time. They scatter because each kind of change has no single
  recipe.

So the target is a mechanism every change follows, plus the few top-level pieces that are known for sure. Module
names and class names are leaves, and they may change.

## The spine

Commands come in, events are appended, state is folded from them, workers react, and views project. Ports sit at
the edge.
- **Logs are the record.** Each subject (an account, a campaign and its cycles, the box) has one append-only log of
  typed events, written through one appender type.
- **State is a pure fold** of its log. An object that carries in-flight state from function to function is a
  missing event plus a fold.
- **Commands are the only way to change anything.** One dispatcher checks a command against the folded state and
  appends its events. All five entry points send commands.
- **Workers do the slow work.** A run is a worker that reads its fold, asks the optimizer, scores through the
  connector and appends results, so a crash and a resume are the same thing.
- **Ports are the only I/O:** the user's systems, model providers, identity and storage. The environment is read
  once, at the edge.
- **Views are projections.** A surface puts them into words and decides nothing.

Every change then has the same recipe: an event type, a fold clause, a command handler and a view field.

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

## How it lands

Six waves of chains with disjoint files. Each wave lands on the shape that makes the next one easiest:
| Wave | What lands | The before-and-after anyone can run |
|---|---|---|
| 1 | One appender for the folded logs; one writer of the money book; the opened account; the first shared node kind; the first run facts on the fold | "How does an optimizer race candidates?" was three race classes in three files; now it is one race whose one switch is its test |
| 2 | One table of refusals; the session stops holding run state; one opener for accounts | "Where is a refusal's status set?" was a status per raise site; now it is one table row |
| 3 | The box log; one fold engine for account commands; resume as the first iteration; one send door; each optimizer declares on its wire what its prompt promises | "What is job X doing?" was eight files and locks; now it is one log, in order |
| 4 | One worker entry and one run entry, the launch carriers gone; forks as two records | "What does a detached run need?" was six sites in four files; now it is a job id |
| 5 | The money book files every hold, ceiling and cycle claim, spend is billed once, and admission is one pure function over the book (the hold module goes), asked at one door for a job of any kind (`admission.py::request_jobs`); the home and the install read once, at the edge | "Where is a launch admitted?" becomes one pure function and one test; an admission appends exactly one book record |
| 6 | Holds as leases: every holder a job whose slot is its value, and a cycle's hold its job's claim (the cycle and pass locks gone) | A delete under a held cycle refuses, read off the claim and the box log with no lock file: a test (`tests/edges/test_admission_holds.py::test_a_delete_under_a_held_cycle_refuses_read_off_its_claim_and_the_box_log`) |

Dropped on 2026-12-02 and reopened on 2026-12-09 (ordered in [`roadmap.md`](roadmap.md) § Sequence): commands
decided by their handlers, L4 as the
same run, the account and identity logs, the stores bag dissolved, the gate stating the piece order, each piece
declaring its own files, the browser as a generated door, bulletins on the box, knobs served from their model, and
the optimizers-as-yaml move past the shared node kinds and each optimizer's declared wire. The spine above stays the
shape; those were moves toward it.

Every link keeps every offline leg's decisions and requests unchanged, unless its brief names a move. Every link
writes its missing fact as a test before it changes code. No link reverses another.

**How progress is judged:** by the demonstration column first. Beside it, each wave reports the package's size, its
classes, its import cycles, its edges against the piece order, and its test lines.
