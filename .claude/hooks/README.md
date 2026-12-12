# Enforcement hooks (optional)

`AGENTS.md` is **context, not enforcement** — an agent *usually* follows it, but compliance isn't
guaranteed. Anthropic's own docs say the same: to block an action regardless of what the model decides,
use a [PreToolUse hook](https://code.claude.com/docs/en/hooks) — a check that runs before a tool call
and can deny it.

**Adopt hooks last.** Start with the gates as written rules; add enforcement once the team trusts the
discipline and wants it guaranteed rather than requested.

## Shipped example: enforce "the human authors every commit"

The edit gate says agents never commit or push. This directory ships a working enforcement of that rule:

- [`block-agent-commits.sh`](block-agent-commits.sh) — the hook script. It receives the tool call as
  JSON on stdin and, when the command is a `git commit` or `git push`, denies it using the
  `hookSpecificOutput` / `permissionDecision` output format the
  [current hook docs](https://code.claude.com/docs/en/hooks) recommend:

  ```json
  {
    "hookSpecificOutput": {
      "hookEventName": "PreToolUse",
      "permissionDecision": "deny",
      "permissionDecisionReason": "Blocked by edit gate: the human authors every commit (AGENTS.md)."
    }
  }
  ```

- [`settings.example.json`](settings.example.json) — the registration. Merge it into your repo's
  `.claude/settings.json` to wire the script to every `Bash` tool call:

  ```json
  {
    "hooks": {
      "PreToolUse": [
        {
          "matcher": "Bash",
          "hooks": [
            { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/block-agent-commits.sh" }
          ]
        }
      ]
    }
  }
  ```

Copy both files into your repo, keep the script executable (`chmod +x`), and the gate is no longer a
request — it's a rule the tooling enforces.

> Keel deliberately does **not** ship an active `.claude/settings.json` in this repo — the hook is an
> example for *your* repo, opted into explicitly, not something that silently activates on clone.

## Shipped example: an audit log behind the evidence rule

The evidence rule says every pass/fail claim shows the command and its raw output. An agent can still
paste output from a run that happened three edits ago — or describe a run that never happened. The
second hook gives you something to check claims *against*:

- [`audit-log.sh`](audit-log.sh) — a `PostToolUse` hook on `Bash` that appends one line per command
  the agent actually ran: UTC timestamp, short session id, the command. It writes to
  `$KEEL_AUDIT_LOG`, else `.claude/logs/audit.log` (Keel's `.gitignore` excludes it — do the same).
  It never blocks and never fails the tool call: no `jq` or an unwritable log is a silent no-op.
- It's already registered in [`settings.example.json`](settings.example.json), next to the commit block.

```text
2026-12-12T09:14:02Z	3f9c2a71	bundle exec rspec spec/models/invoice_spec.rb
2026-12-12T09:15:40Z	3f9c2a71	bundle exec rubocop -a app/models/invoice.rb
```

Agent says "the full suite passes"? `grep rspec .claude/logs/audit.log` — if the last run was one spec
file, the claim is `unverified`, and now you can prove it. It is a log, not a guard: it records what
ran, not what the output said.

Two notes on the mechanics:

- **Simpler alternative:** a hook can also block by printing a reason to stderr and exiting with code
  `2` (only `2` blocks — exit `1` lets the call proceed). The JSON output above is the recommended
  richer interface: it distinguishes `deny` / `ask` / `allow`, and the reason is shown to the model.
- Other gates can be enforced the same way (e.g. block `Edit`/`Write` outside a task's named files).
  Check syntax against the [current docs](https://code.claude.com/docs/en/hooks) before relying on it —
  the interface evolves.
