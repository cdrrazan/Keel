# CLAUDE.md

All project instructions for AI agents live in **[AGENTS.md](AGENTS.md)** — the canonical, tool-neutral
file. Read it first.

@AGENTS.md

<!--
Claude Code reads this file, not AGENTS.md. The `@AGENTS.md` line above imports the canonical rules.
Add Claude-specific notes below this comment only if they don't belong in the tool-neutral AGENTS.md
(e.g. Claude Code slash commands, hook behavior, plan-mode conventions). Keep it short.
-->

## Claude Code notes for maintainers

Kept small on purpose: the rules live in `AGENTS.md` (decision 2026-07-15 in `docs/decisions.md`).

- **Repo:** `cdrrazan/Keel` · public · MIT · author Rajan Bhattarai (@cdrrazan) · github@rajan.dev
- **Branches:** base is `main`. Never commit to `main` directly: branch as `type/short-desc`, open a PR.
- **Commits:** the edit gate in `AGENTS.md` holds — the human authors every commit. When the
  maintainer explicitly asks for commits, make them atomic Conventional Commits, one concern each.
- **Before calling a task done:** run every check listed under "How to run tests" in `AGENTS.md`
  and show the raw output; add a `CHANGELOG.md` `Unreleased` line for user-facing changes.
