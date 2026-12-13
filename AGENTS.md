# M31 Labs product skills

This repository teaches agents to use public M31 Labs products. For a named product, read `skills/using-<product>/SKILL.md`; list the skills with `rg --files skills -g SKILL.md` instead of reading the whole catalog. README.md has the inventory.

- Follow the skill's task boundaries and load references only when their condition applies.
- Before authoring, read `CONTRIBUTING.md` and `templates/SKILL.md`. Keep instructions provider-agnostic, triggers concrete, and a specific "When NOT to use" boundary. When you add, rename or remove a skill, update the inventory table in README.md and the description in `.claude-plugin/plugin.json`.
- Put only decision-critical guidance in entrypoints. Keep examples and detailed procedures in directly linked references with explicit read conditions.
- Check that every link resolves and that the front matter has `name` and `description`. Run each new or changed example against the current release before you merge it, and name that version in the pull request. Do not say an example was run if you did not run it.
- Use public docs, source, CLI output, or examples for API claims. Roadmaps are not shipped behavior.
- This repository is the source of truth for these skills. Change a skill here first; copies installed in an agent's skill folder are updated from this file, never the other way round. Leave uncommitted changes in other skills alone.
