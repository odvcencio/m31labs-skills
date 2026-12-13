---
name: using-buckley
description: |
  Explains how to run Buckley, a tool-first AI agent harness, and its
  repository commands. Load when the user asks to run Buckley (terminal UI,
  one-shot `buckley -p`, browser Mission Control, ACP or LSP), to write a commit
  or pull request with `buckley commit` or `buckley pr`, to review changes with
  `buckley review` or `buckley review-pr`, to plan and execute work with
  Buckley, or to configure its models, backends, trust and approvals.
---

# Using Buckley

## When to reach for Buckley

Use Buckley when the user or the repository asks for it: coding through Buckley's terminal UI or one-shot mode, Buckley-written commits and pull requests, governed review passes, stored plans, model comparison experiments, or an editor agent over ACP.

Follow the repository's instructions first, then the user's latest instruction. A repository that does not mention Buckley does not need Buckley commits.

## What Buckley is

Buckley is an AI agent harness written in Go. One runtime serves the terminal UI, one-shot mode (`buckley -p`), the browser UI (Mission Control), ACP editor clients and an LSP bridge. It reads repository instructions such as `AGENTS.md` and `CLAUDE.md`, routes models, tools and approvals through Arbiter rules, and keeps sessions and evidence in SQLite, so work survives a crash. `buckley plan` writes plans as files under `docs/plans/` in the repository (setting `artifacts.planning_dir`); keep them out of commits.

## Quick start

Install the CLI, set one provider key (OpenRouter, OpenAI, Anthropic or Google), and check the setup:

```bash
go install m31labs.dev/buckley/cmd/buckley@latest
export OPENROUTER_API_KEY="<your key>"
buckley config check
buckley
```

Other surfaces:

```bash
buckley -p "inspect this repo and fix the failing tests"   # one-shot run
buckley serve --browser                                    # Mission Control on 127.0.0.1:4488
buckley acp                                                # ACP agent on stdio
buckley lsp                                                # LSP bridge on stdio
```

## Commits and pull requests

`buckley commit` writes a conventional commit message for the staged changes. Two defaults matter:

- It commits everything that is staged. `buckley commit --yes -- path/a.go path/b.go` stages the named files first but still commits anything else already staged. To commit only certain paths, pass `--paths <path>` (repeatable); add `--exclusive` to stop with an error when anything outside those paths is staged.
- It pushes the current branch after committing. Pass `--push=false` to commit without pushing.

```bash
git add path/a.go path/b.go
git diff --cached                         # check what will be committed
buckley commit --dry-run                  # print the message only
buckley commit --yes --minimal-output     # commit and push, no prompt
buckley commit --yes --push=false         # commit, do not push
```

`buckley pr` writes the pull request title and body from the branch's commits and creates the pull request through the GitHub CLI (`gh`). It pushes the head branch first unless you pass `--push=false`, and `--yes` skips its confirmation prompt.

```bash
buckley pr --dry-run --output pr.txt      # write the text to a file for review
buckley pr --body-file pr.txt --yes       # post that exact text
```

Choose a backend only when the user or the repository names one: `--backend api|codex|claude|agy`, or `BUCKLEY_COMMIT_BACKEND` and `BUCKLEY_PR_BACKEND`.

## Reviews and plans

```bash
buckley review                            # review the working tree (default scope)
buckley review --scope branch             # review the branch against its base
buckley review-pr 123                     # review a GitHub PR with CI and review threads
buckley plan user-auth "Add JWT login with refresh tokens"
buckley execute <plan-id>
```

## When NOT to use Buckley

- A shell command answers the question directly (`git log`, `rg`, one test run). Run it yourself.
- The user asked for analysis only. `buckley execute` and a one-shot task that edits files change the repository.
- The current session can already do the work. A second agent on the same tree adds cost and a second writer.
- The repository does not ask for Buckley commits. Use its normal workflow.

## Going deeper

`buckley <command> --help` prints each command's flags. In the [Buckley repository](https://github.com/odvcencio/buckley):

- [docs/CLI.md](https://github.com/odvcencio/buckley/blob/main/docs/CLI.md): read for the flags and behaviour of `commit`, `pr`, `review`, `plan` and `serve`.
- [docs/CONFIGURATION.md](https://github.com/odvcencio/buckley/blob/main/docs/CONFIGURATION.md): read when you set models, providers, trust levels or approvals.
- [docs/MISSION_CONTROL.md](https://github.com/odvcencio/buckley/blob/main/docs/MISSION_CONTROL.md) and [docs/ACP.md](https://github.com/odvcencio/buckley/blob/main/docs/ACP.md): read when you set up the browser UI or an editor client.
- [docs/goals.md](https://github.com/odvcencio/buckley/blob/main/docs/goals.md): read for durable, resumable goals.
