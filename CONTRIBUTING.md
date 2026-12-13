# Contributing

This repository is open source, but the skill corpus is editorial material for M31 Labs products. Contributions should make agents more accurate, more useful, and less likely to overreach.

## What Belongs Here

- New production-ready skill bodies under `skills/`.
- Corrections to examples, references, and product usage guidance.
- Better activation descriptions that reduce false positives or false negatives.
- Root documentation that helps humans or agents consume the repo.

## What Does Not Belong Here

- Empty skill stubs under `skills/`.
- Private roadmap details or unreleased API promises.
- Promotional copy without concrete usage guidance.
- Contributor/internal implementation skills for product repos. Those are out of scope for v1.

## Adding A Skill

1. Copy `templates/SKILL.md` to `skills/using-<name>/SKILL.md`.
2. Replace the frontmatter with a specific `name` and trigger-focused `description`.
3. Keep the body provider-agnostic markdown.
4. Add reference files, including longer examples, under `skills/using-<name>/references/` only when they provide real depth, and state in `SKILL.md` when to read each one.
5. Keep `SKILL.md` as a short entry point with only decision-critical guidance and the smallest working example.
6. Add a row for the skill to the inventory table in README.md, and update the description in `.claude-plugin/plugin.json` if it names products.

## Skill Checklist

Before opening a pull request, verify:

- `make check` passes.
- The `description` is written in the third person, says what the skill covers and when to load it, names the concrete tasks and product terms that should trigger it, and holds no instructions.
- "When to reach" explains decision signals, not just product benefits.
- "What it is" gives a compact mental model.
- "Quick start" is current and copy-pasteable: the install command and the smallest working example. Longer examples go in `references/` with a stated read condition.
- `SKILL.md` stays short enough to read whole: aim for under 150 lines. `make check` fails a `SKILL.md` over 500 lines.
- "When NOT to use" is present and specific.
- All reference and example links resolve.
- Runnable examples have been run against the current release, and the pull request names that version.
- Install commands use the module path from the product's `go.mod` and `@latest`, unless a specific version is required; then say why.
- Every command and flag in the skill appears in the product's `--help` output or source.
- Claims are backed by public docs, product source, CLI output, or examples.
- The skill can be read by an agent with no private M31 Labs context.

## Review Standard

Activation descriptions are treated like API surface. Small wording changes can change when agents load a skill, so review them carefully.

Prefer small pull requests scoped to one skill or one root-document concern. Do not combine broad prose rewrites with product-behavior changes.
