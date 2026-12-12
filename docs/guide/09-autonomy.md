# 9. Autonomy with brakes

Everything so far assumes the human authors every commit. That is Keel's default, and for most work it
should stay that way. But agents are now good enough to take a ticket all the way to a pull request, and
"never let them" is not a strategy. This chapter covers how to give an agent more autonomy **without
giving up the guarantees of the earlier chapters**. Autonomy is fine. Autonomy without brakes is not.

It is distilled from running an agentic task-to-PR workflow every day: one plan approval, then the
agent builds, tests, reviews, and commits on its own. Each brake below exists because it was missing
once.

## The autonomy ladder

Autonomy isn't a switch. It's a ladder, and each rung is a deliberate choice for a repo (sometimes for a
single task):

| Rung | The agent may | The human | Good for |
|---|---|---|---|
| **0 · Advise** | read, run read-only commands, diagnose, propose | makes every edit and every commit | questions, problem reports, unfamiliar repos |
| **1 · Hands-off edits** | edit the working tree and run checks; leaves changes **unstaged** with suggested commit messages | reviews the diff, authors every commit | **Keel's default** for implementation work; employer/client repos |
| **2 · Local commits** | commit, one concern per commit, on **its own branch or worktree** | reviews the branch, pushes | scoped tasks behind a strong test gate |
| **3 · Draft PR** | push its own branch, open a **draft** PR, fix its own CI failures | marks it ready, merges | a mature gate *and* enforcement hooks in place |

At **every** rung the agent never merges, force-pushes, pushes to a shared branch (`main`, `develop`),
deletes branches, or weakens a check to get green.

Keel's edit gate as written ("diagnosis only until I say *fix*", "never commit or push") is rungs 0 and 1.
Moving up a rung is a **decision**, so it gets a `decisions.md` entry with a "revisit if", just like
choosing a database:

```
## 2026-12-12 — Agents may commit locally on their own branch (rung 2)
Status: accepted
Because: Hands-off runs on this repo needed no human edits before commit in the last month of review;
  writing the commit messages by hand had become the bottleneck, not the safety net.
Rejected rung 3 (draft PRs) because: CI takes 25 min and is flaky on the e2e suite; an agent fixing
  "its" CI failures would chase noise.
Consequences: The commit hook now blocks `git push` and commits on main only; AGENTS.md's edit gate
  names rung 2.
Revisit if: A human has to rewrite agent commits, or the e2e suite stabilises (then consider rung 3).
```

Then update the edit gate in `AGENTS.md` to say which rung applies. There is still **one home** for the
rule. The rung lives in the gate, and the reason lives in the ledger.

## The brakes

Each brake answers a specific way autonomous runs go wrong.

### 1. One checkpoint: the plan

Before touching anything the agent presents **one** plan: the task restated with acceptance criteria,
the files in and out of scope, the approach in a few bullets, the tests that will prove it, the branch
name, and the rung. The human approves it once. After that the agent runs to the end without more
questions. **If the scope has to change mid-run, it stops and plans again.**

Why exactly one: with zero checkpoints the agent drifts from intent. With many, the human starts
rubber-stamping, and a rubber stamp is worse than none because it *looks* like oversight. One
checkpoint, placed before any change, is where human judgment does the most good.

### 2. Hard caps on every loop

Autonomous runs contain loops: review → fix → review, CI red → fix → push. Each loop gets a hard cap:
**three review cycles, three CI fix attempts.** Hitting a cap is a defined outcome, not a failure to
hide: stop, report what's still open, and hand it to the human. An uncapped loop never converges on
correct; it converges on *passing*, which leads straight to the next brake.

### 3. The gate can't be bargained with

Before the work counts as done, the full quality gate must be green: the test suite, the linter, and
any security or migration checks the repo has. The coder role's rule applies with full force:
**never skip, disable, delete, or loosen a check to pass it.** Under a cap and a deadline this is the
first thing an agent reaches for, so the reviewer treats a weakened test in the diff as `fix-first`.

### 4. Isolation

At rungs 2 and 3 the agent works on its **own branch in its own worktree**, created fresh from the
base branch, never in the human's checkout. Its mistakes stay contained, and the human's work in progress
can't be swept into its commits. Rung 1 is the exception on purpose: hands-off changes must land where
the human will commit them.

### 5. Pre-approval is scoped

At rung 3, approving the plan pre-approves the push and the draft PR **for that branch only**. It is not
a standing permission. Don't loosen the permission layer to make autonomous runs smoother. A permission
can't tell "inside an approved run" from "any time", so allowing `git push` for the workflow allows it
everywhere. Keep push prompted (or hooked) and let the plan approval cover the one push it names.

### 6. The never-list lives in enforcement, not prose

Merge, force-push, push to `main`, delete a branch: these are the irreversible ones, so they belong in
a [hook](06-gates.md#from-advice-to-enforcement-hooks) or the tool's permission rules, not only in
`AGENTS.md`. Prose is followed *usually*. The never-list has to hold *always*.

### 7. One off-switch, defined once

Sometimes the human wants the work but not the commit: a client ticket committed under their own name,
or a review they'll post themselves. Don't give each workflow its own opt-out flag, because every new tool
then has to remember to add one and each will name it differently. Define a single **hands-off** rule
once, in `AGENTS.md`, that every workflow reads: on the flag *or* on plain phrases like "don't commit",
"I'll commit", "review only", the agent drops to rung 1 for that task. (Phrase triggers are a
convention the model interprets, not an enforcement layer. That's why brake 6 still matters.)

### 8. Reads are free; writes need a yes

The same graded trust applies outside the repo. An agent with connectors can reach your tracker, chat,
email, docs, and social accounts. **Reading is free. Anything that writes needs an explicit yes for
that item, with a draft shown first.** Comment on a ticket, move a card, send a message, post a
review: each is a write. A posted review defaults to *pending*, visible only to you until you submit it.

### 9. Lower rungs for other people's code

Where someone else owns the outcome (employer and client repos), default to rung 1 regardless of what
you've earned on your own projects. Trust built in one repo doesn't carry over to another.

## Who ratifies when the agent commits?

[Chapter 4](04-ledgers.md#who-owns-an-entry-proposed-vs-ratified) says the commit ratifies a ledger
entry, because the human authors every commit. Above rung 1 that is no longer true, so ratification moves
to the next human act:

- **Rung 2:** the human's **push** ratifies. Review the branch's ledger entries before pushing.
- **Rung 3:** the human's **merge** ratifies. That's one reason the agent never merges: the merge is
  where a person signs off, and at rung 3 it's the only place left.

Until then, agent-drafted entries stay `Status: proposed`, and
[`tools/keel_check.py`](../../tools/keel_check.py) lists them so they can't be forgotten.

## How to climb, and when to step down

**Climb on evidence, one rung at a time.** The signal is boring correctness at the current rung: diffs
you approve without edits, reviewer verdicts that match yours, gate runs that catch real defects. Write
down what you observed in the decision entry. That observation is what its "revisit if" will be checked
against.

**Step down on the first surprise**: an unrequested change, a weakened test, a claim the
[audit log](../../.claude/hooks/README.md) contradicts. Stepping down costs nothing. Supersede the entry
and drop a rung. Stepping down is the system working as designed, not a failure.

← Back to [the guide index](../../README.md#read-the-guide)
