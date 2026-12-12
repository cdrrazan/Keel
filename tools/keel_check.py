#!/usr/bin/env python3
"""keel_check — lint a repo's Keel kernel: AGENTS.md, CLAUDE.md, and the two ledgers.

Your instruction files and ledgers are load-bearing, so treat them like code: check them on every
commit. This script is deliberately one file, standard library only, no network — copy it into any
repo (e.g. as tools/keel_check.py) and run it in CI or a pre-commit hook.

    python3 keel_check.py [REPO_ROOT] [--strict]

What it checks (each finding names the file and line):

  AGENTS.md     exists · within the 200-line budget · the three gates are present ·
                no template placeholders left unfilled
  CLAUDE.md     if present, imports @AGENTS.md (otherwise Claude Code silently ignores AGENTS.md)
  decisions.md  every entry has a valid ISO date, a Status, a Because and a Revisit-if line;
                reports entries still `proposed` (awaiting ratification by a human commit)
  falsified.md  every row has Idea | Verdict | Why | Date, a valid date, and numbers in the Why
                column ("it was slow" is not an entry)

Exit status: 0 when clean, 1 on any error. With --strict, warnings fail too.
Source: https://github.com/cdrrazan/Keel/blob/main/tools/keel_check.py (MIT)
"""
import datetime
import os
import re
import sys

AGENTS_BUDGET = 200
GATES = ("ambiguity gate", "edit gate", "evidence rule")
STATUSES = ("proposed", "accepted", "deprecated", "superseded")
ENTRY_RE = re.compile(r"^##\s+(\S+)\s+[—–-]\s+(.+)$")
# Bracketed lowercase prose that is not a Markdown link/checkbox: "[one-line description]".
PLACEHOLDER_RE = re.compile(r"(?<![!\]])\[([a-z][^\]\n]{3,})\](?![(\[:])")
TEMPLATE_SENTINEL = "Replace the bracketed placeholders"


class Report:
    def __init__(self):
        self.errors, self.warnings, self.notes = [], [], []

    def error(self, where, msg):
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"WARN  {where}: {msg}")

    def note(self, where, msg):
        self.notes.append(f"NOTE  {where}: {msg}")


def prose_lines(text):
    """Yield (line_number, line) for lines outside fenced code blocks and HTML comments."""
    in_fence = in_comment = False
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if in_comment:
            if "-->" in stripped:
                in_comment = False
            continue
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("<!--"):
            in_comment = "-->" not in stripped
            continue
        yield number, line


def valid_date(value):
    try:
        datetime.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def check_agents(root, rep):
    path = os.path.join(root, "AGENTS.md")
    if not os.path.isfile(path):
        rep.error("AGENTS.md", "missing — it is the canonical instruction file (kernel file 1 of 4)")
        return
    text = read(path)
    count = len(text.splitlines())
    if count > AGENTS_BUDGET:
        rep.error("AGENTS.md", f"{count} lines, budget is {AGENTS_BUDGET} — past ~200, agents start "
                               "ignoring the tail. Cut before you add.")
    lowered = text.lower()
    for gate in GATES:
        if gate not in lowered:
            rep.warn("AGENTS.md", f"no '{gate}' found — the three gates belong at the top of the file")
    if TEMPLATE_SENTINEL in text:
        rep.warn("AGENTS.md", "still carries the template's 'replace the placeholders' instruction")
    for number, line in prose_lines(text):
        for match in PLACEHOLDER_RE.finditer(line):
            rep.warn(f"AGENTS.md:{number}", f"unfilled placeholder [{match.group(1)}]")


def check_claude(root, rep):
    path = os.path.join(root, "CLAUDE.md")
    if not os.path.lexists(path):
        return  # optional on Claude Code v2.1.277+, which reads AGENTS.md natively
    if os.path.islink(path) and os.path.basename(os.readlink(path)) == "AGENTS.md":
        return
    if not os.path.isfile(path):
        rep.error("CLAUDE.md", "is a broken link")
        return
    if "@AGENTS.md" not in read(path):
        rep.error("CLAUDE.md", "does not import @AGENTS.md — once any CLAUDE.md exists, Claude Code "
                               "reads only CLAUDE.md files, so every rule in AGENTS.md silently vanishes")


def check_decisions(root, rep):
    rel = os.path.join("docs", "decisions.md")
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        rep.error(rel, "missing — the choices ledger is kernel file 3 of 4 (start it empty)")
        return
    entries, current = [], None
    for number, line in prose_lines(read(path)):
        match = ENTRY_RE.match(line)
        if match:
            current = {"line": number, "date": match.group(1), "title": match.group(2), "fields": {}}
            entries.append(current)
        elif line.startswith("## "):
            current = None
            rep.warn(f"{rel}:{number}", "heading is not an entry — expected '## YYYY-MM-DD — <title>'")
        elif current is not None and ":" in line:
            key, _, value = line.partition(":")
            current["fields"].setdefault(key.strip().lower(), value.strip())

    proposed = 0
    for entry in entries:
        where = f"{rel}:{entry['line']}"
        if not valid_date(entry["date"]):
            rep.error(where, f"'{entry['date']}' is not an ISO date (YYYY-MM-DD)")
        fields = entry["fields"]
        status = fields.get("status", "").split("#")[0].strip().lower()
        if not status:
            rep.error(where, "no 'Status:' line")
        elif not status.startswith(STATUSES):
            rep.error(where, f"status '{status}' is not one of: {', '.join(STATUSES)}")
        elif status == "superseded":
            rep.warn(where, "say what supersedes it: 'superseded by <date> — <title>'")
        if status.startswith("proposed"):
            proposed += 1
        if "because" not in fields:
            rep.error(where, "no 'Because:' line — a decision without its reason is just a rule")
        if "revisit if" not in fields:
            rep.error(where, "no 'Revisit if:' line — name the condition that would reopen this")
    if proposed:
        rep.note(rel, f"{proposed} entr{'y' if proposed == 1 else 'ies'} still 'proposed' — "
                      "carry no authority until a human commit ratifies them")
    return len(entries)


def check_falsified(root, rep):
    rel = os.path.join("docs", "falsified.md")
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        rep.error(rel, "missing — the killed-ideas ledger is kernel file 4 of 4 (start it empty)")
        return
    rows, examples, header_seen = 0, 0, False
    for number, line in prose_lines(read(path)):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue  # the |---|---| separator
        if not header_seen:
            header_seen = True
            continue
        rows += 1
        where = f"{rel}:{number}"
        if len(cells) < 4:
            rep.error(where, f"{len(cells)} columns — expected Idea | Verdict | Why | Date")
            continue
        idea, verdict, why, date = cells[0], cells[1], cells[2], cells[-1]
        if idea.startswith("_e.g._"):
            examples += 1
        if not verdict:
            rep.error(where, "empty Verdict")
        if not valid_date(date):
            rep.error(where, f"'{date}' is not an ISO date (YYYY-MM-DD)")
        if not re.search(r"\d", why):
            rep.warn(where, "Why has no numbers — record the mechanism *and* the measurement, "
                            "or someone will re-run it hoping it's faster now")
    if examples:
        rep.note(rel, f"{examples} example row(s) marked _e.g._ — delete them once you have real entries")
    return rows


def main(argv):
    strict = "--strict" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = args[0] if args else "."
    if not os.path.isdir(root):
        print(f"keel_check: {root} is not a directory")
        return 2

    rep = Report()
    check_agents(root, rep)
    check_claude(root, rep)
    decisions = check_decisions(root, rep)
    killed = check_falsified(root, rep)

    for line in rep.errors + rep.warnings + rep.notes:
        print(line)
    failed = bool(rep.errors) or (strict and bool(rep.warnings))
    summary = (f"keel_check {os.path.abspath(root)}: {len(rep.errors)} error(s), "
               f"{len(rep.warnings)} warning(s); {decisions or 0} decision(s), "
               f"{killed or 0} killed idea(s)")
    print(("FAIL " if failed else "OK   ") + summary)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
