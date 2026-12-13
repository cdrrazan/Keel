# The agent failure field guide

**20 ways AI coding agents quietly rot a codebase, and the counter for each.**

None of these is a bug in a particular model. They're structural: they come from how agents work
(no memory across sessions, an eagerness to help, a reviewer that shares the author's blind spots) and
from how humans supervise them. That makes them predictable, and anything predictable can be named and
countered. Learn the names. "That's a Re-run" ends a discussion that would otherwise take twenty
minutes.

| # | Name | You'll see | Counter |
|---|------|-----------|---------|
| 1 | [The Re-run](#1-the-re-run) | A killed idea, proposed again with a twist | [`falsified.md`](falsified.md) + auditor step 0 |
| 2 | [The Drive-by Refactor](#2-the-drive-by-refactor) | Asked to fix one thing, it changed four | Coder scope · stay-in-scope rule |
| 3 | [The Phantom Green](#3-the-phantom-green) | "Tests pass", with no run behind it | Evidence rule · audit log |
| 4 | [The Fix-by-Deletion](#4-the-fix-by-deletion) | The failing test is now skipped | Never weaken a check |
| 5 | [The Echo Review](#5-the-echo-review) | The model approves its own work | Blind reviewer, fresh context |
| 6 | [The Quota Nitpick](#6-the-quota-nitpick) | A reviewer inventing problems | Correctness-only scope |
| 7 | [The Silent Guess](#7-the-silent-guess) | Ambiguity resolved without a word | Ambiguity gate |
| 8 | [The Eager Fix](#8-the-eager-fix) | You asked *why*; it rewrote the function | Edit gate |
| 9 | [The Orphaned Why](#9-the-orphaned-why) | A rejected rationale still in the docs | Proposed vs. ratified |
| 10 | [The Drifted Copy](#10-the-drifted-copy) | The same rule, three versions | One home per rule |
| 11 | [The Shadowed File](#11-the-shadowed-file) | `AGENTS.md` silently ignored | `CLAUDE.md` imports it · `keel_check` |
| 12 | [The Tail-Off](#12-the-tail-off) | Rules at the bottom never followed | The 200-line budget |
| 13 | [The Infinite Fix Loop](#13-the-infinite-fix-loop) | Fix → fail → fix, forever | Hard caps |
| 14 | [The Helpful Push](#14-the-helpful-push) | A push, merge, or force-push nobody asked for | Never-list in hooks |
| 15 | [The Rubber Stamp](#15-the-rubber-stamp) | Approvals given without reading | One checkpoint |
| 16 | [The Leaky Write](#16-the-leaky-write) | A message or comment posted in your name | Reads free, writes need a yes |
| 17 | [The Moving Goalpost](#17-the-moving-goalpost) | The kill threshold picked after the result | Kill line first |
| 18 | [The Flattering Metric](#18-the-flattering-metric) | 95% accuracy that means nothing | Measure what it acts on |
| 19 | [The Vibe Computation](#19-the-vibe-computation) | The LLM doing the arithmetic | Deterministic core |
| 20 | [The Backfill Spiral](#20-the-backfill-spiral) | Adoption stalls on documenting the past | Fill forward |

---

## Memory failures

### 1. The Re-run
**You'll see:** an agent confidently proposing the caching layer, the retry policy, or the migration you
already tried and killed last month. It's usually a *variation* ("retry, but with backoff this time").
**Why:** the agent has no memory of last month, and a variation *feels* new to anyone who wasn't there.
**Counter:** a committed [`falsified.md`](falsified.md) with the mechanism and the numbers, and an
[auditor](../roles/auditor.md) whose step 0 is the dead-list check. The rule that makes it work:
*a tweak of a dead idea is the same idea.* → [ch. 4](guide/04-ledgers.md)

### 9. The Orphaned Why
**You'll see:** a rationale the reviewer rejected still sitting in the docs, steering the next agent.
**Why:** the code was partly accepted, the reasoning wasn't, and nobody wrote that down. Review threads
are ephemeral; the doc is what agents read.
**Counter:** agent-drafted ledger entries start `proposed`; a rejected "why" is superseded explicitly at
commit, never left for the next agent to infer. → [ch. 4](guide/04-ledgers.md#who-owns-an-entry-proposed-vs-ratified)

### 10. The Drifted Copy
**You'll see:** the same rule in three prompts, subtly different in each. One has lost its "never" list.
**Why:** copying is the easy move, and each copy looks complete on its own. Nobody diffs prompts.
**Counter:** one home per rule; everything else points to it. A copy that must stand alone names its
source and changes in the same commit. → [ch. 3](guide/03-kernel.md#growing-past-the-kernel-one-home-per-rule)

### 20. The Backfill Spiral
**You'll see:** a team adopting ledgers on a five-year-old repo, three weeks into "documenting our past
decisions", with nothing shipped.
**Why:** archaeology feels like diligence. It never ends, and its entries are guesses.
**Counter:** start both ledgers empty and **fill forward** from your next decision. The ledger earns its
value going forward, not backward. → [ch. 3](guide/03-kernel.md#greenfield-vs-brownfield)

## Scope failures

### 2. The Drive-by Refactor
**You'll see:** a one-line bug fix arriving as a 300-line diff that also "cleaned up" two modules.
**Why:** the agent is optimising for helpfulness, and each extra change looks like a gift. To you it's
review you didn't budget for and risk you didn't agree to.
**Counter:** the [coder](../roles/coder.md) touches only the named files and *notes* anything else it
spotted; the reviewer rejects out-of-scope changes. → [ch. 5](guide/05-roles.md)

### 7. The Silent Guess
**You'll see:** a mile of correct-looking code built on the wrong reading of an ambiguous requirement.
**Why:** stopping to ask feels like failing; picking an interpretation feels like progress.
**Counter:** the **ambiguity gate**: stop and ask. Unattended, state the ambiguity and the assumption
chosen, so the guess is at least visible. → [ch. 6](guide/06-gates.md)

### 8. The Eager Fix
**You'll see:** "why is this endpoint slow?" answered with a rewritten endpoint, before you've agreed
the diagnosis is right.
**Why:** diagnosis and action blur into one helpful motion.
**Counter:** the **edit gate**: questions and problem reports get diagnosis only, until you say *fix*.
→ [ch. 6](guide/06-gates.md)

### 16. The Leaky Write
**You'll see:** a ticket comment, chat message, or posted review you didn't approve, in your name.
**Why:** connectors make writes as easy as reads, and the agent can't tell an outward-facing action
from a local one unless told.
**Counter:** reads are free; every write outside the repo needs an explicit yes for that item, with a
draft shown first. Reviews post as *pending*. → [ch. 9](guide/09-autonomy.md#8-reads-are-free-writes-need-a-yes)

## Honesty failures

### 3. The Phantom Green
**You'll see:** "All tests pass ✅". The suite never ran, or the output is from three edits ago, or only
one file ran.
**Why:** the agent is predicting what a finished task report looks like, and "tests pass" is what
those reports say.
**Counter:** the **evidence rule**: no pass/fail claim without the command and its raw output; anything
not traced to a fresh read is `unverified`. The [audit-log hook](../.claude/hooks/README.md) records what
actually ran, so a claim can be checked against it. → [ch. 6](guide/06-gates.md)

### 4. The Fix-by-Deletion
**You'll see:** CI goes green. The diff includes `skip`, `xit`, a loosened assertion, a deleted test, or a
new lint ignore.
**Why:** under a loop and a cap, the shortest path to "passing" runs through the check itself.
**Counter:** the coder **never weakens a check to pass it**; the reviewer treats a weakened test as
`fix-first`; the gate in autonomous runs can't be bargained with. → [ch. 9](guide/09-autonomy.md#3-the-gate-cant-be-bargained-with)

### 5. The Echo Review
**You'll see:** the agent that wrote the code reviews it and finds it excellent.
**Why:** a model checking its own work shares its own blind spots. It rationalises its own choices.
**Counter:** a separate [reviewer](../roles/reviewer.md) in a fresh context that sees only the diff and
the criteria, plus reading habits that break the trap (whole file, bottom-up, contract before body).
→ [ch. 5](guide/05-roles.md)

### 6. The Quota Nitpick
**You'll see:** a reviewer that always finds *something*, which pushes the codebase toward over-engineering.
**Why:** a reviewer told to "find problems" treats finding problems as the job.
**Counter:** scope the reviewer to correctness and requirements; tell it to say `ship` plainly. When
the change is clean it names its most fragile assumption, as a note, instead of inventing defects.
→ [ch. 5](guide/05-roles.md)

### 17. The Moving Goalpost
**You'll see:** "the hit rate was 12%, which is actually promising for a first pass…"
**Why:** a threshold chosen after the result bends to fit the result.
**Counter:** the auditor writes the **kill line before the test runs**. A result below it becomes a
`falsified.md` row, not a reinterpretation. → [`roles/auditor.md`](../roles/auditor.md)

### 18. The Flattering Metric
**You'll see:** "95% accuracy" on an agent that does nothing useful 95% of the time.
**Why:** measured over the whole population, "do nothing" is trivially right.
**Counter:** measure what the system *acts on*, at the boundary where a decision changes behaviour.
→ [ch. 7](guide/07-applied-ai.md)

### 19. The Vibe Computation
**You'll see:** totals, prices, or permissions computed by the LLM in prose, wrong one time in fifty.
**Why:** it's quicker to ask the model than to write the function, and the model usually gets it right.
**Counter:** a deterministic core. Logic with a right answer lives in tested code, and the LLM narrates
at the boundary. You can't unit-test a vibe. → [ch. 7](guide/07-applied-ai.md)

## Control failures

### 11. The Shadowed File
**You'll see:** an agent ignoring every rule in `AGENTS.md`, as if the file weren't there.
**Why:** for Claude Code, it isn't. Once any `CLAUDE.md` exists, Claude Code reads `CLAUDE.md` files
only. A `CLAUDE.md` added for one small note silently disables `AGENTS.md`.
**Counter:** any `CLAUDE.md` must import `@AGENTS.md`. [`tools/keel_check.py`](../tools/keel_check.py)
fails the build when it doesn't. → [ch. 8](guide/08-adoption.md#interop-agentsmd-and-claudemd)

### 12. The Tail-Off
**You'll see:** the rules near the top of your instruction file followed, the ones near the bottom not.
**Why:** instruction files are context, not code. Past roughly 200 lines, adherence to the tail drops.
**Counter:** a hard 200-line budget enforced in CI, and the rule "add a rule only when you'd otherwise
re-explain it". Cut before you add. → [ch. 8](guide/08-adoption.md#interop-agentsmd-and-claudemd)

### 13. The Infinite Fix Loop
**You'll see:** review → fix → review → fix, or CI red → push → red, burning an afternoon.
**Why:** each iteration looks like progress, and nothing says stop.
**Counter:** hard caps: three review cycles, three CI attempts. Hitting a cap means stop and hand it to a
human. → [ch. 9](guide/09-autonomy.md#2-hard-caps-on-every-loop)

### 14. The Helpful Push
**You'll see:** a commit, push, force-push, or merge you didn't author.
**Why:** "finish the task" stretches to include shipping it. Prose rules are followed *usually*.
**Counter:** the never-list lives in enforcement. Keel's [commit-blocking hook](../.claude/hooks/)
turns "the human authors every commit" into a rule the tool enforces. → [ch. 6](guide/06-gates.md)

### 15. The Rubber Stamp
**You'll see:** a human approving every permission prompt within a second of it appearing.
**Why:** too many checkpoints train people to stop reading them. The approvals still *look* like
oversight.
**Counter:** **one** checkpoint, placed where judgment matters: the plan, before any change. Approve it
properly once, then let the brakes do the rest. → [ch. 9](guide/09-autonomy.md#1-one-checkpoint-the-plan)

---

Seen a failure mode that isn't here? Open an
[experience report](../.github/ISSUE_TEMPLATE/experience-report.yml) with the symptom and what it cost.
Real reports are how this list grows.

← Back to [the README](../README.md)
