#!/usr/bin/env bash
# Evidence rule, applied to Keel's own tooling: prove tools/keel_check.py passes the kernels Keel
# ships (this repo + both worked examples) and catches each defect it claims to catch.
set -euo pipefail

check="$(pwd)/tools/keel_check.py"
fail=0

for repo in . examples/greenfield-linkli examples/brownfield-billing; do
  if ! python3 "$check" "$repo" >/dev/null; then
    echo "FAIL — should pass: $repo"; python3 "$check" "$repo" || true; fail=1
  fi
done

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# A kernel with one of every defect the checker documents.
mkdir -p "$tmp/bad/docs"
{
  echo "# AGENTS.md"
  echo "- **What this is:** [one-line description of the project]"
  for _ in $(seq 1 205); do echo "filler"; done
} > "$tmp/bad/AGENTS.md"
echo "# CLAUDE.md — forgot the import" > "$tmp/bad/CLAUDE.md"
cat > "$tmp/bad/docs/decisions.md" <<'EOF'
# Decisions
## 2026-13-40 — Bad date, no fields
## 2026-01-02 — Unknown status
Status: maybe
Because: reasons
Revisit if: never
EOF
cat > "$tmp/bad/docs/falsified.md" <<'EOF'
| Idea | Verdict | Why | Date |
|------|---------|-----|------|
| Cache it | killed | it was slow | 2026-01-01 |
| Two columns only | killed |
| Retry | killed | 0% recovery over 2 weeks | yesterday |
EOF

out="$(python3 "$check" "$tmp/bad" || true)"
expect=(
  "AGENTS.md: 207 lines, budget is 200"
  "no 'ambiguity gate' found"
  "unfilled placeholder [one-line description of the project]"
  "CLAUDE.md: does not import @AGENTS.md"
  "'2026-13-40' is not an ISO date"
  "no 'Status:' line"
  "status 'maybe' is not one of"
  "Why has no numbers"
  "columns — expected Idea | Verdict | Why | Date"
  "'yesterday' is not an ISO date"
  "FAIL keel_check"
)
for e in "${expect[@]}"; do
  if ! grep -qF -- "$e" <<<"$out"; then echo "FAIL — missing finding: $e"; fail=1; fi
done

# An empty-but-valid kernel (the recommended day-one state) passes; --strict holds it to zero warnings.
mkdir -p "$tmp/good/docs"
printf '# AGENTS.md\n**Ambiguity gate.** x\n**Edit gate.** x\n**Evidence rule.** x\n' > "$tmp/good/AGENTS.md"
printf '@AGENTS.md\n' > "$tmp/good/CLAUDE.md"
printf '# Decisions\n' > "$tmp/good/docs/decisions.md"
printf '| Idea | Verdict | Why | Date |\n|---|---|---|---|\n' > "$tmp/good/docs/falsified.md"
if ! python3 "$check" "$tmp/good" --strict >/dev/null; then
  echo "FAIL — empty kernel should pass --strict"; python3 "$check" "$tmp/good" --strict || true; fail=1
fi

if [ "$fail" -eq 0 ]; then
  echo "keel_check behaves: 3 shipped kernels pass, ${#expect[@]} planted defects caught, empty kernel passes --strict"
fi
exit "$fail"
