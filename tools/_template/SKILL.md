# SKILL.md — <Tool Name>

> **Replace this entire file when integrating a real tool.** This template shows the required structure and approximate length (500–800 words). Write SKILL.md FIRST, before the wrapper code. If you can't articulate the tool clearly here, you don't understand it well enough to wrap it.

## What This Tool Does

One paragraph. What problem does it solve? What stage of the pipeline does it belong to? What inputs does it consume and what outputs does it produce? Be specific: not "simulates things" but "cycle-accurate full-system simulation of CPUs, memory, and devices for x86, ARM, RISC-V."

## Canonical Invocation

The single most common way to run this tool, as a code block:

```bash
<tool> --config /path/to/config.yaml --output /path/to/output/
```

If the tool has multiple invocation modes (e.g., gem5's `gem5.opt` vs. `gem5.fast`), pick one as canonical and document the others under "Variants" below.

## Where The Schemas Live

- Input config: `config/schemas/input.schema.json`
- Output results: `config/schemas/results.schema.json`

Always validate configs before invocation; always validate results before writing the handoff.

## Common Gotchas

3–5 specific things the agent will get wrong if it doesn't know them. Examples:
- "Tool emits warnings to stdout that the parser must ignore. Errors go to stderr."
- "Run directories must be empty before invocation; tool refuses to overwrite."
- "Default timeout for the build step is 5 minutes; large configs need this raised to 30 minutes."
- "Tool's --version output format changed in v24; older versions need a different parser path."

## Output Format

What the tool's raw output looks like (briefly). Reference docs/ for the full format spec. Example:

```
gem5 produces stats.txt with one statistic per line:
  <stat_name>     <value>     # <description>
The parser in wrapper/parser.py extracts a fixed set of stats into results.csv.
```

## Variants

If the tool has alternate modes worth knowing about (debug build, fast build, etc.), document them here. Otherwise omit this section.

## Performance Characteristics

Approximate runtime expectations:
- Minimal example (`examples/minimal/`): ~30 seconds.
- Typical example (`examples/typical/`): ~10 minutes.
- Large workload (full SPEC trace, etc.): hours to days.

This guides the timeout policy.

## When To Read More

Point at specific files in `docs/`:
- `docs/configs.md` — full configuration reference.
- `docs/calibration.md` — calibration status against published silicon results.
- `docs/known-issues.md` — version-specific bugs and workarounds.

## Determinism

Declare the determinism class (matches `manifest.yaml`):
- `deterministic` — same inputs → identical outputs.
- `stochastic-bounded` — random elements; document variance bounds.
- `wall-clock-dependent` — outputs depend on host wall-clock or system load.

## What Not To Do

- Don't run the tool on workloads larger than `examples/typical/` without explicit architect approval — runtimes can become days.
- Don't assume the tool's output format is stable across versions; check the version in the wrapper.
- Don't bypass the wrapper to call the tool directly. The wrapper sets up environment, validates inputs, captures outputs in the handoff format, and computes hashes. Direct invocation breaks reproducibility.

---

**Length check:** SKILL.md should be 500–800 words. If yours is shorter, you're probably not telling the agent enough. If it's longer, move detail into `docs/` and link to it.
