# AGENTS.md — instructions for AI coding agents

This is the canonical instruction file for agents working in this repo. It is tool-neutral. Claude Code
reads `CLAUDE.md`, which imports this file. Keep this file **short** — if it grows past ~200 lines, agents
start ignoring the tail. Add a rule only when you'd otherwise re-explain it.

> This file is filled in for **Keel itself** — the repo eats its own dog food. The blank starter
> template to copy into *your* project is [`templates/AGENTS.md`](templates/AGENTS.md).

---

## The gates (read before doing anything)

**Ambiguity gate.** Confused or ambiguous? **Stop and ask.** If you are running unattended, state the
ambiguity and which assumption you chose — silent resolution of confusion is never acceptable.

**Edit gate.** Questions and problem reports get **diagnosis only** — report findings, change nothing —
until I explicitly say *fix* or *implement*. **Never commit or push.** The human authors every commit.

**Evidence rule.** A claim about the code that doesn't trace to a **fresh read** of the code is labelled
`unverified`. No silent failures. For any pass/fail claim, show the raw output — the command you ran and
what it returned — not a summary that says "it works."

## Project map

- **What this is:** Keel — a copy-pasteable discipline kit (prose, templates, role prompts, one hook)
  that keeps codebases trustworthy under heavy AI-agent editing. No application code.
- **Stack:** Markdown; one self-contained HTML page (`docs/site/index.html`); bash + Python helper
  scripts; GitHub Actions CI; GitHub Pages deploy.
- **How to run it:** nothing runs — the deliverable is the files. The web guide is
  `docs/site/index.html` (open in a browser; deployed to keel.byaru.com on push to main).
- **How to run tests:** `python3 .github/scripts/check_links.py` (link integrity),
  `bash .github/scripts/test_hook.sh` (hook behavior), `python3 tools/keel_check.py . --strict`
  (kernel lint) and `bash .github/scripts/test_keel_check.sh` — a claim that checks pass must
  include the raw output.
- **How to lint/format:** no linter; match surrounding prose style and ~110-column wrapping.
- **Domain terms:** kernel = the four starter files; ledgers = `decisions.md` + `falsified.md`;
  gates = the three rules above; roles = coder/reviewer/auditor; proposed vs. ratified = agent-drafted
  ledger entries carry no authority until a human commit promotes them; rungs = the autonomy ladder
  levels 0–3 in guide ch. 9 (Keel's default is rung 1).
- **Landmines:** `docs/site/index.html` mirrors `docs/guide/` **by hand** — a content change usually
  needs both. `docs/site/CNAME` must not be deleted. This file doubles as the live example of itself —
  the blank template adopters copy is `templates/AGENTS.md`, and `templates/` + `examples/` are
  user-facing copy material. CI hard-fails if this file exceeds 200 lines. `tools/keel_check.py`
  encodes the ledger formats from guide ch. 4 — change a format, change the checker and its test.
  The web guide's failure table is copied from `docs/failure-modes.md` — keep the 20 rows in sync.

## Working rules

- **One canonical value per concept; one choke point per external dependency.** Don't scatter the same
  constant or the same API client across the codebase.
- **Deterministic core.** Business logic is deterministic and testable. The LLM narrates at the boundary;
  it never does the computing that a function should.
- **Stay in scope.** Touch only the files named in the task. No "while I'm here" fixes — raise them
  separately.

## The ledgers (your memory lives here, not in the tool)

- **`docs/decisions.md`** — every deliberate choice gets one home, a date, and a "revisit if." Before
  proposing an approach, check whether it's already decided.
- **`docs/falsified.md`** — every idea we killed, with the mechanism and the numbers. **A tweak of a dead
  idea is the same idea.** Before proposing something, check it isn't already on this list.

## Roles

Non-trivial work runs through separate agents, each with its own prompt in `roles/`:
- **Coder** (`roles/coder.md`) — implements one scoped step. Never commits.
- **Reviewer** (`roles/reviewer.md`) — adversarial, blind to the author's reasoning, tries to refute.
- **Auditor** (`roles/auditor.md`) — checks an idea against `docs/falsified.md` first.

## Reporting format

When you report a result: **verdict first**, then metrics against a *named* baseline, then caveats, then
your recommendation last. Measure what the system actually acts on, not the whole population.
