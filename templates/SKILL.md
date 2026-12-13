---
name: using-<product-or-subsystem>
description: |
  Explains <product>, <one line on what it is>. Load when the user is trying
  to <concrete task>, is choosing between <product> and <common alternatives>,
  or is working with <specific product concepts>.
---

# Using <Product Or Subsystem>

## When to reach for <product or subsystem>

Describe concrete trigger signals. Name the jobs where this product or subsystem is the right tool and the competing choices an agent might otherwise reach for.

## What <product or subsystem> is

Give the durable mental model in one compact section. Avoid marketing language. Explain the product in terms that help an agent make implementation decisions.

## Quick start

Give the install command (the module path from the product's `go.mod`, with `@latest`) and the smallest useful example. Prefer copy-pasteable commands or code. Do not use ellipses in runnable snippets. Put longer examples in `references/`. Keep `SKILL.md` as a short entry point: only decision-critical guidance and this smallest example go here, and details go in directly linked references with a stated read condition.

## When NOT to use <product or subsystem>

List the cases where this product or subsystem is the wrong fit, too heavy, too early, or likely to mislead an implementation.

## Going deeper

- `references/<topic>.md`: Read when <specific condition>.
