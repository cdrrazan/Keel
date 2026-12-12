# 5. The three roles

> Principle 8: **implementer, reviewer, and auditor are different agents.**

The reason is simple and now well-documented: **a single model that checks its own work is an echo
chamber.** It rationalizes its own choices. Splitting the work across separate agents — each with a
different job and a different view — breaks that. This "adversarial" split is no longer a fringe idea; it
shows up in [Anthropic's own best-practices](https://code.claude.com/docs/en/best-practices) and in the
documented [adversarial code review](https://asdlc.io/patterns/adversarial-code-review/) pattern.

The three prompts are ready to paste from [`roles/`](../../roles/).

## Coder — [`roles/coder.md`](../../roles/coder.md)

Implements **one scoped step** of an already-approved plan. Touches only the named files. No "while I'm
here" fixes. **Never commits.** Stops on ambiguity. For any "it works" claim, shows the command and its
raw output. Two rules close the most common escape hatches: it **never weakens a check to pass it** (no
skipped, deleted, or loosened tests), and after **three failed attempts at the same fix it stops and
reports** instead of looping.

## Reviewer — [`roles/reviewer.md`](../../roles/reviewer.md)

Runs in a **fresh context**, sees **only the diff and the acceptance criteria — not the coder's
reasoning.** Its job is to **refute** the change, not bless it. Verdict is one of `ship` / `fix-first` /
`can't-verify`.

**The one nuance to get right:** a reviewer told to "find problems" will invent them, driving
over-engineering — this is a documented failure mode. So the reviewer here is scoped to **correctness and
requirements only**, and is explicitly told to say "ship" plainly when the work is sound rather than
manufacture nitpicks. Adversarial, but not theatrical.

**The other nuance: the self-review trap.** When the reviewer is the same model as the coder, it shares
the coder's mental model — so the code "looks right" because it matches what it would have written. A
fresh context removes the coder's *reasoning*, not the model's *habits*. So the prompt also changes *how*
the reviewer reads: the whole file, not just the diff; bottom-up; each function's contract stated before
its body; every external call assumed to fail. And when the change is clean, the reviewer doesn't go
quiet — it says what it checked and names the **single most fragile assumption** the change rests on, as a
note. That keeps a `ship` verdict honest without a quota of invented findings.

## Auditor — [`roles/auditor.md`](../../roles/auditor.md)

Vets an *idea* before a coder touches it. **Step 0 is always the dead-list check:** read
[`falsified.md`](../falsified.md), and if the idea (or a tweak of a killed one) is there, stop. Then check
it against accepted decisions. Then, if it's genuinely new, name the cheapest test that would falsify it —
and write the **kill line before the test runs** ("hit rate below 20% over 7 days kills it"). A threshold
chosen after the result bends to fit it; one chosen first turns a failed test into a `falsified.md` row.

## How they fit together

```
   idea ──► AUDITOR ──► (worth-testing?) ──► approved plan
                                                  │
                                                  ▼
                                                CODER ──► diff
                                                  │
                                                  ▼
                              REVIEWER (blind) ──► ship / fix-first / can't-verify
                                                  │
                                                  ▼
                                        human authors the commit
```

## Separation is a mechanism, not a label

Pasting three role prompts into one long conversation is **not** three roles — the "reviewer" can read
everything the "coder" thought. Separation means a **fresh context** that receives only what the role
should see. Two practical consequences:

- **Check that delegation really happens.** A "workflow agent" whose prompt says "hand the diff to
  the reviewer" only gets a fresh reviewer if it can actually start one. In Claude Code, a subagent can
  spawn subagents of its own only while it holds the `Agent` tool and is above the nesting depth limit
  (three layers below the main conversation by default, set by `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`;
  [docs](https://code.claude.com/docs/en/sub-agents), checked 2026-12-12). At the limit, or without that
  tool, it does the delegated work itself, in its own context: the review you asked for becomes a
  self-review. The safest layout is to run the coder → reviewer loop from the main session (or a
  script), which can always start each role fresh.
- **Cap the loop.** Reviewer finds defects → coder fixes → reviewer again. Without a limit this can churn
  forever. Cap it (three review cycles is a good default); hitting the cap means stop and hand the open
  findings to a human, not one more lap.

You don't need all three for a one-line change — that's principle 15. Reach for the reviewer when a change
is non-trivial; reach for the auditor once `falsified.md` has enough entries that re-runs become a real
risk.

→ Next: [The gates](06-gates.md)
