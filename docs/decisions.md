# Decisions Ledger

Every deliberate choice gets **one home, a date, and a "revisit if."** This is where the *why* lives so
that six months and ten thousand agent-edits from now, anyone can see what was chosen and under what
condition to reconsider it.

**Format** (lightweight by default; the bracketed fields are borrowed from
[ADR/MADR](https://adr.github.io/madr/) — use them when a decision is weighty enough to warrant it):

```
## YYYY-MM-DD — <Decision title>
Status: accepted            # proposed | accepted | superseded by <date/title> | deprecated
Because: <the deciding reason>
Rejected <alternative> because: <why>
Consequences: <what this now commits us to — the trade-off we accepted>
Revisit if: <the condition that would reopen this>
```

Keep entries **imperative and specific** — "We use Postgres", not "We should probably use Postgres." Once
a decision is accepted, don't rewrite it; add a **new** entry that supersedes it and mark the old one
`Status: superseded`. The ledger is append-only history, not a live document.

**Proposed vs. ratified.** An entry an agent drafts starts `Status: proposed` — a claim, not a record.
The **commit ratifies it** (the human authors every commit), promoting it to `accepted`. If a reviewer
keeps the code but rejects the reasoning, the author supersedes the proposed entry rather than letting a
rejected "why" stand. Full rationale in the guide:
[Who owns an entry](guide/04-ledgers.md#who-owns-an-entry-proposed-vs-ratified).

---

<!--
The entries below are THIS repo's real decisions — Keel eats its own dog food (see CONTRIBUTING.md).
When you copy this file into your own project, delete them and start empty. Fill forward; never backfill.
-->

## 2026-07-15 — AGENTS.md canonical, CLAUDE.md as an import stub
Status: accepted
Because: AGENTS.md is the open, tool-neutral standard adopted across Codex, Cursor, Amp, and others; one canonical file avoids maintaining two divergent copies.
Rejected duplicating content into CLAUDE.md because: Two copies drift; the stub's `@AGENTS.md` import gives Claude Code the same rules for free.
Consequences: Claude-specific notes must stay small and live below the import in the stub.
Revisit if: Claude Code gains native AGENTS.md support (tracked in anthropics/claude-code#6235), making the stub unnecessary.

## 2026-07-15 — One flat decisions.md over numbered ADR files
Status: accepted
Because: Keel optimizes for the smallest thing a solo dev or small team will actually maintain; one file with dated entries has near-zero ceremony.
Rejected docs/decisions/NNNN-*.md (MADR-style) because: Numbering, cross-file supersede links, and tooling are weight most adopters won't carry — and the format above borrows MADR's useful fields (Status, Consequences) anyway.
Consequences: Very decision-heavy teams may outgrow the flat file; the guide (ch. 4) documents graduating to numbered ADRs when that hurts.
Revisit if: Entries regularly exceed ~50 and searching/superseding in one file becomes the friction.

## 2026-07-15 — Web guide ships as one self-contained HTML file
Status: accepted
Because: docs/site/index.html with zero external dependencies (no fonts, scripts, or images fetched) deploys anywhere — GitHub Pages, any static host, or opened from disk.
Rejected a static-site generator because: A build step, a theme, and a dependency tree are permanent maintenance for a single page.
Consequences: Styling is hand-maintained in one <style> block; contributors edit HTML directly.
Revisit if: The guide grows past one page or needs search/navigation a single document can't carry.

## 2026-07-24 — Ship the enforcement hook as example files, not an active settings.json
Status: accepted
Because: The guide promised a hook example in `.claude/hooks/` but the repo only described it in prose; shipping `block-agent-commits.sh` + `settings.example.json` makes the claim real, and CI now proves the behavior (`.github/scripts/test_hook.sh`) per the evidence rule.
Rejected shipping an active `.claude/settings.json` because: It would silently enforce the edit gate on anyone who clones Keel itself — enforcement must be opted into explicitly ("adopt hooks last"), and it would block Keel's own maintenance sessions.
Consequences: Adopters copy two files and merge the snippet into their own settings; the hook script must stay in sync with the Claude Code hook interface (checked against current docs, 2026-07).
Revisit if: Claude Code's hook interface changes, or adopters report the copy-and-merge step as real friction.

## 2026-07-24 — Root AGENTS.md is filled in for Keel; the blank starter moves to templates/
Status: accepted
Because: The root file carried unfilled bracketed placeholders, so agents working *on Keel* read "[one-line description of the project]" — a dogfooding failure in the repo's most-read file. Filling it makes it both real instructions and a live example.
Rejected keeping the root file blank because: A repo that preaches "fill the project map" while shipping its own unfilled contradicts itself; adopters still get a clean starter at `templates/AGENTS.md`.
Consequences: README/guide copy instructions point at `templates/AGENTS.md`; the root file and the template can drift and must be reconciled deliberately.
Revisit if: Adopters routinely copy the root file by mistake and ship Keel's project map into their repos.

## 2026-11-17 — Keep the CLAUDE.md import stub despite native AGENTS.md support
Status: accepted
Because: The 2026-07-15 "revisit if" fired — Claude Code v2.1.277+ reads AGENTS.md natively — but only when no CLAUDE.md exists; once any CLAUDE.md is present it reads CLAUDE.md files only. A stub that imports `@AGENTS.md` is the one layout that works on every Claude Code version and still lets adopters add Claude-specific notes.
Rejected deleting CLAUDE.md from the kernel because: Older Claude Code versions and non-default "Project instructions" settings still read CLAUDE.md only, and an adopter who later adds a CLAUDE.md without the import silently loses every rule.
Consequences: The guide now states the stub is optional on v2.1.277+ but must import `@AGENTS.md` whenever it exists; the kernel stays four files.
Revisit if: Claude Code reads AGENTS.md alongside CLAUDE.md by default, or the pre-2.1.277 install base becomes negligible.

## 2026-07-16 — Ledger entries are proposed until ratified by the commit
Status: accepted
Because: In agent-heavy repos a stale "why" is more dangerous than stale code, so entries need a single ratification point and an explicit supersede path — a rejected rationale must never stay authoritative.
Rejected letting the next agent infer staleness from the diff + review comments because: Inference about intent violates the evidence rule, and review threads live outside the committed ledger — the source of truth would leak into ephemeral PR discussion.
Consequences: Agent-drafted entries start Status: proposed; the committing party owns the authoritative entry; partial-accept supersedes explicitly. Documented in guide ch. 4.
Revisit if: A future workflow makes review threads first-class committed artifacts that agents can treat as authoritative.

## 2026-12-12 — Ship a one-file kernel linter (tools/keel_check.py)
Status: proposed
Because: Every rule about the kernel (200-line budget, CLAUDE.md must import @AGENTS.md, ledger fields, numbers in falsified rows) was enforced by human review only; the CLAUDE.md-shadowing landmine in particular fails silently. A deterministic check turns those rules into evidence, the same move the hook made for the edit gate.
Rejected a packaged CLI (pip/npm) because: Keel is "not a framework you install" — one stdlib-only Python file an adopter copies keeps zero dependencies and zero install step.
Consequences: The checker's rules must track the guide (ledger formats, budget); CI runs it on Keel itself with --strict and proves it against planted defects (`.github/scripts/test_keel_check.sh`).
Revisit if: Adopters need checks a single file can't hold, or the ledger formats change enough that the checker becomes the friction.

## 2026-12-12 — Document an autonomy ladder; the default stays at rung 1
Status: proposed
Because: Agentic task-to-PR workflows are now routine, and Keel only said "if you relax the human-in-the-loop assumption…" without saying how. Adopters were left to invent their own brakes; the ones that work (one plan checkpoint, hard loop caps, worktree isolation, branch-scoped pre-approval, one hands-off switch) are known from daily use.
Rejected keeping "the human authors every commit" as the only supported mode because: Teams climb anyway; a documented ladder with brakes is safer than an undocumented jump. Rejected making a higher rung the default because: Keel's guarantees (edit gate, ratification by commit) are built on rung 1.
Consequences: Guide ch. 9 + web guide section; ratification moves to the push (rung 2) or merge (rung 3); climbing is itself a decisions.md entry. The root and template AGENTS.md stay at rung 1.
Revisit if: Adopters report the ladder's brakes as insufficient in practice, or tool permission layers gain per-run scoping that changes brake 5.
