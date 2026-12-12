<!--
Paste-in prompt: adopt Keel in an existing (or new) repo in one pass.
Paste everything below the line into Claude Code, Codex, Cursor, or any coding agent, from the repo root.
The agent drafts the four kernel files from what it can prove about your repo, changes no code, commits
nothing, and hands back a report. You review the diff and author the commit.
Source: https://github.com/cdrrazan/Keel/blob/main/templates/adopt-keel-prompt.md (MIT)
-->

---

# Task: adopt Keel in this repository

Keel is a small discipline kit that keeps a codebase trustworthy under heavy AI-agent editing:
<https://github.com/cdrrazan/Keel>. Install its **kernel** here: four files, no code changes.

## Rules for this task (they override your defaults)

- **Change no existing code, config, or tests.** You may create only: `AGENTS.md`, `CLAUDE.md`,
  `docs/decisions.md`, `docs/falsified.md`, and (step 6, optional) `tools/keel_check.py`. If one of them
  already exists, follow step 2. Do not delete or rewrite anything else.
- **Never commit, push, or open a PR.** Leave every change unstaged. I author the commit.
- **Evidence rule.** Every fact you write into the project map must come from a file you actually read
  in this session. Cite it in your report (`package.json → scripts.test`). If you can't prove a fact,
  write `unverified — ask the maintainer` in its place. Never guess a command.
- **Ambiguity gate.** If something is genuinely ambiguous (two test commands, a monorepo with several
  stacks), state the ambiguity and the assumption you chose. Never resolve it silently.
- Don't start servers, databases, or containers. Don't install dependencies.

## 1. Survey (read-only)

Read the README, the dependency manifests and lockfiles, the CI configuration, and any task runner
(`Makefile`, `package.json` scripts, `justfile`, `bin/`, `scripts/`). Find:

- what the project is (one line), its stack, and how to run it;
- the **exact** test, lint, and format commands. CI config is the strongest evidence, because it's what
  actually runs;
- domain terms that mean something specific here;
- **landmines**: generated files ("DO NOT EDIT" headers, codegen output), vendored code, migrations that
  are already applied, and external contracts (public routes, env var names, DB schemas, CLI flags,
  file formats other systems read).

Also list every existing agent-instruction file: `AGENTS.md`, `CLAUDE.md`, `.cursorrules`,
`.cursor/rules/`, `.github/copilot-instructions.md`, `GEMINI.md`, `.windsurfrules`.

## 2. Existing instruction files

- **`AGENTS.md` exists:** keep every existing rule. Add the three gates (step 3) at the top and fill any
  missing project-map fields. List anything that conflicts with the gates in your report instead of
  deleting it.
- **`CLAUDE.md` exists without `@AGENTS.md`:** this is a silent failure. Once any `CLAUDE.md` exists,
  Claude Code reads only `CLAUDE.md` files and ignores `AGENTS.md`. Add `@AGENTS.md` as its first line
  and leave its other content where it is. Propose (don't perform) moving tool-neutral rules into
  `AGENTS.md`.
- **Other tools' rule files:** leave them. In the report, list which of their rules duplicate or
  contradict `AGENTS.md`, so I can choose one home for each rule.

## 3. Write `AGENTS.md` (keep it under 200 lines)

Use this structure. The gates go in verbatim:

```markdown
# AGENTS.md — instructions for AI coding agents

## The gates (read before doing anything)

**Ambiguity gate.** Confused or ambiguous? **Stop and ask.** If you are running unattended, state the
ambiguity and which assumption you chose — silent resolution of confusion is never acceptable.

**Edit gate.** Questions and problem reports get **diagnosis only** — report findings, change nothing —
until I explicitly say *fix* or *implement*. **Never commit or push.** The human authors every commit.

**Evidence rule.** A claim about the code that doesn't trace to a **fresh read** of the code is labelled
`unverified`. No silent failures. For any pass/fail claim, show the raw output — the command you ran and
what it returned — not a summary that says "it works."

## Project map
- **What this is:** …
- **Stack:** …
- **How to run it:** …
- **How to run tests:** … — a claim that tests pass must include this command's raw output.
- **How to lint/format:** …
- **Domain terms:** …
- **Landmines:** …

## Working rules
- **One canonical value per concept; one choke point per external dependency.**
- **Stay in scope.** Touch only the files named in the task. No "while I'm here" fixes.
- **Never weaken a check to pass it** — no skipped, deleted, or loosened tests or lint rules.

## The ledgers (your memory lives here, not in the tool)
- **`docs/decisions.md`** — every deliberate choice: one home, a date, a "revisit if." Check it before
  proposing an approach.
- **`docs/falsified.md`** — every idea we killed, with mechanism and numbers. **A tweak of a dead idea
  is the same idea.** Check it before proposing anything.

## Reporting format
Verdict first, then metrics against a named baseline, then caveats, then your recommendation last.
```

If there is no `CLAUDE.md`, create one containing just `@AGENTS.md`. Claude Code v2.1.277+ reads
`AGENTS.md` natively, but older versions don't, and this way an extra note added later can't
shadow the rules.

## 4. Create the two ledgers, empty

`docs/decisions.md`: a title and this format block. **No entries.**

```
## YYYY-MM-DD — <Decision title>
Status: proposed            # proposed | accepted | superseded by <date — title> | deprecated
Because: <the deciding reason>
Rejected <alternative> because: <why>
Consequences: <the trade-off accepted>
Revisit if: <the condition that would reopen this>
```

`docs/falsified.md`: a title, the rule "a tweak of a dead idea is the same idea", and an empty table:
`| Idea | Verdict | Why (mechanism + numbers) | Date |`.

**Do not backfill history.** The ledgers fill forward from the next decision. The one exception: if the
repo's own docs, ADRs, or comments already record a decision *with its reason*, list it in your report
as a candidate entry. Don't write it into the ledger.

## 5. Verify

Run the test command you found **once**. Paste the exact command and its raw output (trimmed to the
summary lines) in your report. If it fails or needs a service that isn't running, do not fix anything.
Record the result as the baseline.

## 6. Optional: lint the kernel

If you have network access, download
<https://raw.githubusercontent.com/cdrrazan/Keel/main/tools/keel_check.py> to `tools/keel_check.py`,
run `python3 tools/keel_check.py .`, and include its raw output. Fix only findings in the four kernel
files.

## 7. Report, then stop

Verdict first (`kernel ready` / `kernel ready, N unverified fields` / `blocked`), then:

1. files created or changed, with one line each;
2. every project-map fact and the file it came from, plus each `unverified` field and the question I
   need to answer;
3. landmines found, with evidence;
4. conflicts between existing instruction files, with one recommended home for each rule;
5. candidate ledger entries (not written);
6. the test baseline: the command and its raw output;
7. a suggested commit message: `Adopt Keel: AGENTS.md, CLAUDE.md stub, empty ledgers`.

Then stop. Don't start the next task.
