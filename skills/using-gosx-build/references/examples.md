# using-gosx-build examples

Usage examples for one task each, not a checklist. Commands and flags match `gosx help` for v0.64.0 on 2026-12-13; the commands were not run.

Core commands:

```bash
gosx init my-app
gosx dev my-app
gosx check my-app/app/page.gsx
gosx compile my-app/app/page.gsx
gosx fmt my-app/app
gosx build my-app
gosx deploy check my-app/dist
gosx export my-app
```

Performance and size:

```bash
gosx perf --json --budget perf-budget.json http://localhost:3000/
gosx perf budget perf.json perf-budget.json
gosx size --json dist
gosx perf compare base.json next.json
gosx visual --update http://localhost:3000/
```

Ask the installed CLI for exact command shape:

```bash
gosx help
gosx build --help
gosx assets plan --help
```
