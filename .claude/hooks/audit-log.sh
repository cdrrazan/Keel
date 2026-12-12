#!/usr/bin/env bash
# Backs the evidence rule with a record: appends every shell command the agent runs to an
# append-only log, so "the tests pass" can be checked against whether the tests were ever run.
#
# PostToolUse hook for the Bash tool. Claude Code sends the finished tool call as JSON on stdin.
# Log: $KEEL_AUDIT_LOG, else <project>/.claude/logs/audit.log (gitignore it).
# Never blocks and never fails the tool call: a missing jq or an unwritable log is a silent no-op.
# Hook interface: https://code.claude.com/docs/en/hooks
set -u

command -v jq >/dev/null 2>&1 || { cat >/dev/null; exit 0; }

input="$(cat)"
cmd="$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)" || exit 0
[ -n "$cmd" ] || exit 0
session="$(printf '%s' "$input" | jq -r '.session_id // "-"' 2>/dev/null)"

log="${KEEL_AUDIT_LOG:-${CLAUDE_PROJECT_DIR:-.}/.claude/logs/audit.log}"
mkdir -p "$(dirname "$log")" 2>/dev/null || exit 0
# One line per command: newlines inside a command are flattened so the log stays greppable.
printf '%s\t%s\t%s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "${session:0:8}" \
  "$(printf '%s' "$cmd" | tr '\n' ' ')" >> "$log" 2>/dev/null || true
exit 0
