<!-- Thanks for contributing. Two minutes here saves a review round-trip. -->

## What this changes

<!-- One or two sentences. -->

## Type of change

- [ ] Correction (link, typo, factual drift, contradiction)
- [ ] New rule, chapter, template, or file (link the proposal issue)
- [ ] Tooling / CI (`tools/`, `.github/`, `.claude/hooks/`)
- [ ] Repo housekeeping (config, community files)

## Which chapter / principle it serves

<!-- e.g. "ch. 4 (ledgers)" or "principle 15 (grow when it hurts)". If it adds something new,
     link the proposal issue where the friction was established. -->

## Checks

- [ ] Internal links pass: `python3 .github/scripts/check_links.py`
- [ ] Kernel lint passes: `python3 tools/keel_check.py . --strict`
- [ ] Tooling tests pass (if `tools/` or `.claude/hooks/` touched): `bash .github/scripts/test_keel_check.sh`,
      `bash .github/scripts/test_hook.sh`
- [ ] `AGENTS.md` is still under ~200 lines (if touched)
- [ ] Guide chapter changes are mirrored in `docs/site/index.html` (if touched)
- [ ] Templates in `templates/` are still copy-paste ready (if touched)
- [ ] `CHANGELOG.md` has an `Unreleased` entry (for user-facing changes)
- [ ] This isn't a tweak of something already rejected (checked `docs/decisions.md`)
