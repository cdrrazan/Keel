#!/usr/bin/env bash
# Evidence rule, applied to Keel's own claims: prove the shipped enforcement
# commit hook denies agent commits/pushes and leaves everything else alone, and that the
# audit-log hook records commands without ever blocking.
set -euo pipefail

hook=".claude/hooks/block-agent-commits.sh"

deny=(
  'git commit -m "x"'
  'git push origin main'
  'git -C /some/repo push'
  'cd subdir && git commit --amend'
)
allow=(
  'git status'
  'git log --oneline'
  'git diff HEAD~1'
  'echo git commitment'
)

fail=0
for c in "${deny[@]}"; do
  out=$(jq -n --arg c "$c" '{tool_input:{command:$c}}' | bash "$hook")
  if [ -z "$out" ]; then echo "FAIL — should deny: $c"; fail=1; fi
done
for c in "${allow[@]}"; do
  out=$(jq -n --arg c "$c" '{tool_input:{command:$c}}' | bash "$hook")
  if [ -n "$out" ]; then echo "FAIL — should allow: $c"; fail=1; fi
done

# The audit-log hook records every command, one line each, and never blocks or fails the call.
audit=".claude/hooks/audit-log.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export KEEL_AUDIT_LOG="$tmp/logs/audit.log"
for c in 'bundle exec rspec' $'printf "a\nb"' 'git status'; do
  out=$(jq -n --arg c "$c" '{session_id:"abcdef123456",tool_input:{command:$c}}' | bash "$audit")
  if [ -n "$out" ]; then echo "FAIL — audit hook must stay silent: $c"; fail=1; fi
done
lines=$(wc -l < "$KEEL_AUDIT_LOG")
if [ "$lines" -ne 3 ]; then echo "FAIL — expected 3 audit lines, got $lines"; cat "$KEEL_AUDIT_LOG"; fail=1; fi
if ! grep -qP '^\d{4}-\d\d-\d\dT[\d:]+Z\tabcdef12\tbundle exec rspec$' "$KEEL_AUDIT_LOG"; then
  echo "FAIL — audit line format"; cat "$KEEL_AUDIT_LOG"; fail=1
fi
if ! KEEL_AUDIT_LOG=/proc/nope/audit.log bash "$audit" <<<'{"tool_input":{"command":"ls"}}'; then
  echo "FAIL — an unwritable log must not fail the tool call"; fail=1
fi

if [ "$fail" -eq 0 ]; then
  echo "hooks behave: ${#deny[@]} commands denied, ${#allow[@]} allowed; audit log wrote $lines lines"
fi
exit "$fail"
