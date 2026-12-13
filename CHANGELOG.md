# Changelog

All notable changes to Keel are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and Keel aims to follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) — for a docs kit, that means:

- **major** — a breaking change to file names, ledger formats, or role contracts adopters depend on;
- **minor** — a new rule, chapter, template, or file;
- **patch** — corrections, wording, and fixes that change nothing structural.

## [Unreleased]

### Added
- **Repo housekeeping:** `.editorconfig` (spaces, LF, UTF-8) and `.gitattributes` (LF for the shell
  hooks); a Claude Code maintainer section below the `@AGENTS.md` import in `CLAUDE.md`; an Author
  section in the README.
- **`templates/adopt-keel-prompt.md` — a one-paste install.** A prompt for any coding agent that
  drafts the kernel from what it can prove about the repo (each project-map fact cited to a file it
  read, the rest `unverified`), handles existing `AGENTS.md`/`CLAUDE.md`/other tools' rule files
  without deleting anything, starts both ledgers empty, records a test baseline, changes no code, and
  commits nothing. Linked from guide ch. 8 and the web guide.
- **The agent failure field guide** (`docs/failure-modes.md`) — 20 named failure modes (The Re-run,
  The Phantom Green, The Fix-by-Deletion, The Shadowed File, The Rubber Stamp, …), each with the
  symptom, the mechanism, and the Keel counter, linked to the chapter that implements it. Appendix A
  of the web guide.
- **Guide ch. 9 — Autonomy with brakes.** The autonomy ladder (advise → hands-off edits → local
  commits → draft PR), the never-list that holds at every rung, and nine brakes distilled from daily
  agentic task-to-PR use: one plan checkpoint, hard loop caps, an unbargainable gate, isolation,
  branch-scoped pre-approval, enforcement for the never-list, one hands-off switch, reads-free/writes-
  need-a-yes, and lower rungs for other people's code. Also covers who ratifies ledger entries when the
  agent commits. Mirrored in the web guide.
- **`tools/keel_check.py` — a one-file kernel linter** (stdlib Python, no install). Checks the
  AGENTS.md line budget, gates and unfilled placeholders; that a `CLAUDE.md` imports `@AGENTS.md`;
  that every `decisions.md` entry has a date, Status, Because and Revisit-if; and that every
  `falsified.md` row has a date and *numbers* in its Why column. CI runs it on Keel itself
  (`--strict`) and proves it against planted defects (`.github/scripts/test_keel_check.sh`).
- **A second hook example: `.claude/hooks/audit-log.sh`** — a `PostToolUse` hook that appends every
  shell command the agent runs to `.claude/logs/audit.log`, so a "tests pass" claim can be checked
  against whether the tests were ever run. Registered in `settings.example.json`; never blocks; CI
  proves its format and its no-op behaviour on an unwritable log.
- **The enforcement hook is now actually shipped:** `.claude/hooks/block-agent-commits.sh` (denies
  agent `git commit`/`git push` via the `hookSpecificOutput`/`permissionDecision` interface current
  Claude Code hook docs recommend) plus `settings.example.json` to register it. Previously the hook
  was only described in prose. CI now proves the hook's behavior on every push
  (`.github/scripts/test_hook.sh`) — the evidence rule, applied to Keel's own claims.
- **`templates/AGENTS.md`** — the blank starter template. Keel's root `AGENTS.md` is now filled in
  for this repo itself (dogfooding); README and adoption guide point adopters at the template.
- **Worked examples** under `examples/` — a greenfield (`linkli`) and a brownfield (`billing`) scenario
  with filled-in `AGENTS.md` and ledgers, so the model is easy to grasp from real content.
- **ELI5 explainer** — a "five-year-old version" of the pitch (robots, LEGO, two notebooks) in the
  README, guide chapter 1, and the web guide.
- **Ledger chapter:** a "Who owns an entry: proposed vs. ratified" section codifying that agent-drafted
  entries are proposed claims ratified at commit, and that a rejected rationale is superseded explicitly.

### Changed
- **Issue templates are now GitHub issue forms** (`correction.yml`, `proposal.yml`,
  `experience-report.yml`) with the same fields, required inputs, and a verdict dropdown.
- PR template lists every CI check, the web-guide mirror, and the CHANGELOG entry; CONTRIBUTING
  documents branch naming and Conventional Commits; Dependabot groups minor/patch Action bumps (max 5
  open PRs); `checks` also runs on pushes to `develop`.
- Security and conduct reports now go to github@rajan.dev.
- **README rebuilt around adoption:** a "Sound familiar?" hook drawn from the failure field guide, an
  *Install in 60 seconds* section (one-paste prompt, or four files plus the linter via `curl`), the
  autonomy ladder at a glance, an FAQ, and a "Kept by Keel" badge for adopters.
- **Guide ch. 3: "Growing past the kernel: one home per rule."** Why copied rules drift (with a real
  case of a condensed prompt that silently lost half its rules), and four rules that prevent it: one
  canonical home, tiered loading, one labelled allowed copy synced in the same commit, and linting.
  Mirrored in the web guide.
- **Deeper role prompts.** Coder: never weaken a check to pass it; three failed attempts at the same
  fix → stop and report; no side effects outside the task. Reviewer: concrete techniques to break the
  self-review trap (whole file, bottom-up, contract before body, every external call fails), deleted or
  loosened tests are `fix-first`, and a clean review names its most fragile assumption instead of
  inventing defects. Auditor: write the kill line before the test runs. Guide ch. 5 adds
  "Separation is a mechanism, not a label" (fresh contexts, check that delegation really happens, cap the loop).
- **Refreshed external references** (verified 2026-11-17): Claude Code v2.1.277+ now reads `AGENTS.md`
  natively, and anthropics/claude-code#6235 is closed. The `CLAUDE.md` stub stays in the kernel (now
  optional) — with a new landmine documented: once any `CLAUDE.md` exists, Claude reads *only*
  `CLAUDE.md` files, so the stub must import `@AGENTS.md`. Updated README, adoption chapter, web guide,
  and research analysis (also: spec-kit's `/speckit-*` command namespace; AGENTS.md repo traction).
  New decision entry in `docs/decisions.md`, ratified as `accepted`. Hook interface re-checked: unchanged.
- Standardized the project name to **Keel** across the guide, README, web guide, and templates.
- **Refreshed Anthropic references** (verified 2026-07): the `CLAUDE.md` → `@AGENTS.md` import stub is
  now the interop pattern officially documented in Anthropic's memory docs, not just a community
  workaround — noted in the README, adoption chapter, research analysis, and web guide. Native
  AGENTS.md support (anthropics/claude-code#6235) remains open.

## [0.1.0] — 2026-07-15

First public release.

### Added
- **The minimal kernel:** `AGENTS.md` (gates + project map), the `CLAUDE.md` import stub, and the two
  ledgers — `docs/decisions.md` and `docs/falsified.md` — with ADR/MADR-informed formats.
- **The three role prompts:** `roles/coder.md`, `roles/reviewer.md` (with the over-flagging guard), and
  `roles/auditor.md` (dead-list check first).
- **The eight-chapter guide** under `docs/guide/`, plus a self-contained web version at
  `docs/site/index.html` (deployed to <https://keel.byaru.com>).
- **Templates** (`templates/`), an eval-harness scaffold (`evals/`), and an optional enforcement-hook
  example (`.claude/hooks/`).
- **The research analysis** comparing Keel to spec-kit, Kiro, AGENTS.md, and ADR practice
  (`docs/research/playbook-analysis.md`).
- **Project scaffolding:** CI (internal-link check + a 200-line budget on `AGENTS.md`), GitHub Pages
  auto-deploy, issue/PR templates, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and this changelog.

[Unreleased]: https://github.com/cdrrazan/Keel/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/cdrrazan/Keel/releases/tag/v0.1.0
