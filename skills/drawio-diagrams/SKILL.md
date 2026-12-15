---
name: drawio-diagrams
description: Create clean, committable draw.io (.drawio) diagrams — architecture diagrams, deployment/CI pipelines, flowcharts, system and data-flow maps, sequence/decision diagrams. Use this WHENEVER the user wants a diagram, flowchart, architecture or pipeline picture, a .drawio / draw.io file, or to "visualize" / "map out" / "draw" / "sketch" a system or flow — even if they don't say "draw.io" explicitly. Authors the native .drawio XML directly (opens + edits in the draw.io app and the VS Code draw.io extension) and verifies the layout has no overlaps before handing it over.
---

# draw.io diagrams

A diagram earns its keep only if it reads **at a glance**: clear shapes, nothing overlapping, little text, bold consistent colours, one obvious direction of flow. A diagram is a *picture, not a document* — if a box needs a paragraph inside it, the box is wrong and the words belong in a small callout (or nowhere).

## How to produce the file

Author the **native `.drawio` file** (mxGraph XML) directly, with the **Write tool**. Why this and not other paths:

- A `.drawio` file is committable, diffable, and opens/edits in both the draw.io desktop app and the VS Code draw.io extension — so the user can keep tweaking it.
- The draw.io **MCP server is an interactive bridge** to a *live browser canvas* (it adds shapes to an already-open diagram). It can't emit a file headlessly and may not be connected — don't depend on it.
- Writing the file with the Write tool (not a bash heredoc) sidesteps every shell-quoting trap.

Start from `assets/template.drawio` and keep `references/mxgraph-cheatsheet.md` open for cell/edge syntax, shapes, the palette, and escaping rules.

## The five rules (and the why behind each)

**1. No overlapping shapes — and *verify* it in two passes, don't eyeball it.**
Overlaps are the single thing that makes a diagram look broken, and when you're placing shapes by typing x/y coordinates you genuinely cannot see them. Verify in two passes, because each catches what the other can't:
```
python3 <skill-dir>/scripts/validate_drawio.py <file.drawio>            # pass 1: geometry
python3 <skill-dir>/scripts/validate_drawio.py <file.drawio> --render   # pass 2: render + LOOK
```
- **Pass 1 (geometry):** confirms valid XML, finds content shapes whose boxes overlap, nodes only *partly* inside a zone, overlapping zones, a node sitting in its zone's **title row**, and over-long labels.
- **Pass 2 (render):** geometry is only a pre-filter — it cannot see **wrapped text overflowing a box** or **edge labels floating over a node**, which are the overlaps a human notices first. `--render` exports a PNG via the draw.io desktop app; **open / Read that PNG and actually look.** This step is not optional — a bbox check that says "clean" can still render with collisions.

Lay out on a grid with **40–60px gaps** between adjacent shapes, and start the **first node in a band ≥26px below the band's top edge** — a band's title is part of the band cell, so a node placed in that title row collides with it (the most common "checker says clean but it looks broken" bug; pass 1 now flags it as a *title collision*). Fix and re-run both passes until clean.

**2. Minimal text.**
Each node is **1–3 short lines**; bold the one key word. When you feel the urge to explain, resist putting it in the node — drop it in a small **callout note** in a side column, and keep that to one short line too. Aim for labels under ~60 characters. The shapes and arrows carry the structure; the text only labels it. Dense boxes are the most common way a diagram becomes unreadable.

**3. Bold, consistent colours that *mean* something.**
Colour is for grouping, not decoration. Choose a small palette and colour-code by zone or category. Fill a grouping band with a light tint and give the shapes inside a **saturated stroke of the same hue** — white-fill boxes with a coloured outline read crisply on a tinted band. Then highlight just the **1–2 most important nodes** in a contrasting colour so the eye lands there first. Palette + paste-ready styles are in the cheatsheet.

**4. One obvious flow direction.**
Pick top→bottom *or* left→right and commit to it. Then **align the main-flow nodes on a single axis** (same centre-x for a vertical flow) so the connecting arrows are dead straight. Straight aligned edges never cross; scattered nodes with diagonal edges turn into spaghetti. Branches and side-notes go *off* the spine, never through it.

**5. Structure the canvas.**
Group related steps inside labelled **zone bands** (light background rectangles drawn *before* the nodes so the nodes sit on top). Give the diagram a short title. Keep explanatory callouts in their own column so they can never collide with the flow.

## Workflow

1. **Plan first.** Write down the nodes, the flow between them, and which group/zone each belongs to. Choose the direction.
2. **Lay out on a grid.** Assign x/y so the main flow is one straight aligned line with 40–60px gaps; place zone bands behind it; reserve a side column for callouts.
3. **Write the `.drawio`** from the template, applying the palette and the escaping rules.
4. **Validate in two passes** (rule 1): geometry, then `--render` and **Read the PNG**. Fix overlaps, title collisions, and verbose/overflowing labels; re-run both until clean.
5. **Hand off.** Give the user the path, note it opens in the draw.io VS Code extension or app, and — having looked at the render yourself — point out anything you deliberately left or any box still worth a human eyeball.

## Label escaping (the traps that bite)
Labels live in the XML `value="..."` attribute as escaped HTML:
- Bold = `&lt;b&gt;text&lt;/b&gt;`, line break = `&lt;br&gt;`.
- **Keep literal `<`, `>`, `&` out of label text** — write words ("SHA", "and") instead of `<sha>` / `&`. A literal angle bracket needs awkward double-escaping (`&amp;lt;`); just avoid it.
- Apostrophes are fine inside the double-quoted attribute.
- Author the file with the **Write tool**, never a bash heredoc — apostrophes and single quotes inside `$( … )` / `${VAR:?msg}` break shell parsing and waste a debugging cycle.

See `references/mxgraph-cheatsheet.md` for the full syntax, shape list, palette table, and layout numbers that work.
