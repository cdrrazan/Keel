# 3. The minimal kernel

The smallest thing that counts as "set up." Resist adding more until the kernel's absence causes real
friction — that's principle 15, *grow when it hurts.*

## The four files

```
your-repo/
├── AGENTS.md          # the rules + the project map
├── CLAUDE.md          # a stub that imports AGENTS.md
└── docs/
    ├── decisions.md   # choices made
    └── falsified.md   # ideas killed
```

That's it. Version control you already have. A README you probably have. Everything else in Keel —
roles, hooks, evals, the `docs/ai` and `docs/plans` split — is **growth**, not kernel. Don't add it on
day one.

## Two tracks: code-first vs. docs-first

**Code-first projects** (there's already code, or there will be immediately) add three things to the
kernel *right away*:
- a **lockfile-pinned environment** (uv.lock, package-lock.json, poetry.lock…),
- **linting/formatting** wired up,
- **one passing test.** Just one — so the evidence rule has something to point at from the start.

**Docs-first projects** (research, specs, a design phase before any code) **defer** all three. There's
nothing to lint or test yet. Add them the moment real code arrives, not before.

## Greenfield vs. brownfield

The kernel is identical whether the repo is brand-new or five years old. What differs is *how you fill the
ledgers*:

- **Greenfield:** the ledgers start empty and grow with the project. Natural.
- **Brownfield:** the ledgers **also** start empty — and you **fill them forward**, from your next decision
  and your next killed experiment. **Do not backfill** years of history; that's an archaeology project that
  never ends. The ledger earns its value going forward, not backward.

The whole kit is additive. Dropping it into an existing repo changes **no code** — you add four files and
start writing down what you decide and what you kill from that day on.

## Growing past the kernel: one home per rule

Instructions multiply as you grow: the repo's `AGENTS.md`, your personal global rules, a subsystem's
extras, each role and skill prompt, the templates other repos copy. The easy move is to paste a rule
into every place that needs it. **Don't. Copies drift.**

A real case: one rulebook for a dozen accounts was copied, condensed, into three different agent prompts.
Months later, one condensed copy had quietly lost half its "never" rules and six of the platforms in
active use. Nobody noticed, because each copy looked complete on its own. The fix was not syncing the
three copies. That fixes today's drift and guarantees the next one. The fix was to give the rules **one
home** and turn every prompt into a thin pointer to it. After that, the rulebook grew by three accounts
with edits to one file.

Four rules keep a growing instruction set honest:

- **One canonical home per rule.** Everything else *points* ("see `AGENTS.md` → Edit gate") and never
  restates. Principle 11, applied to prose: one canonical value per concept.
- **Load what every session needs; read the rest on demand.** `AGENTS.md` stays short because it's read
  every time. A 200-line style guide that only matters when writing release notes lives in its own
  file, and the instructions say *when* to read it. That's principle 1: instructions live in tiers.
- **One allowed copy, labelled.** Some things must stand alone: a template other repos copy, or a
  paste-in prompt for a tool that can't read your files. That copy is allowed. Its header names its
  source, and a change to the source updates the copy **in the same commit**.
- **Lint what you can.** Broken references, unfilled placeholders, a `CLAUDE.md` that forgot to import
  `@AGENTS.md`, a file past its budget: a script catches these deterministically. Keel ships one:
  [`tools/keel_check.py`](../../tools/keel_check.py).

Keel follows its own rule: its web guide is a hand-kept copy of `docs/guide/`, and its `AGENTS.md`
lists that copy as a landmine, so every content change updates both.

→ Next: [The two ledgers](04-ledgers.md)
