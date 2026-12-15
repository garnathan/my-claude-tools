# mxGraph / .drawio cheatsheet

Everything needed to hand-author a clean `.drawio` file. Skim it, copy what you need.

## File skeleton
```xml
<mxfile host="app.diagrams.net">
  <diagram id="d1" name="My Diagram">
    <mxGraphModel dx="1100" dy="800" grid="1" gridSize="10" pageWidth="940" pageHeight="920">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- every cell below: parent="1" -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```
**Draw order = document order.** Put zone/background cells *before* the nodes so the nodes render on top of their band.

## A node (vertex)
```xml
<mxCell id="n1" value="&lt;b&gt;Build&lt;/b&gt;&lt;br&gt;push image"
        style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#1565C0;"
        vertex="1" parent="1">
  <mxGeometry x="180" y="120" width="240" height="50" as="geometry" />
</mxCell>
```

## An edge
```xml
<mxCell id="e1" value="push"
        style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=block;strokeColor=#444;"
        edge="1" parent="1" source="n1" target="n2">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```
For **straight, non-crossing** arrows give the source and target the same centre-x (vertical flow) or centre-y (horizontal flow). A dashed connector to a side-note: add `dashed=1;endArrow=none;exitX=0;exitY=0.5;entryX=1;entryY=0.5;` and keep the note vertically aligned with its node so the line stays horizontal.

## Shapes (drop into `style=`)
| Use | style |
|---|---|
| Box / step | `rounded=1;whiteSpace=wrap;html=1` |
| Registry / datastore | `shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1` |
| Gate / decision | `shape=hexagon;perimeter=hexagonPerimeter2` or `rhombus;whiteSpace=wrap;html=1` |
| Callout note | `shape=note;whiteSpace=wrap;html=1;size=12` |
| Zone band (background) | `rounded=1;verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;opacity=60` |
| Title / free text | `text;html=1;align=left;fontSize=14` |
| Actor | `shape=umlActor` |
| Cloud | `ellipse;shape=cloud` |

## Bold palette — fill / stroke pairs
| Hue | Fill | Stroke |
|---|---|---|
| Blue | `#E3F2FD` | `#1565C0` |
| Green | `#E8F5E9` | `#2E7D32` |
| Amber | `#FFF3E0` | `#E65100` |
| Highlight (yellow) | `#FFF9C4` | `#F9A825` |
| Note (pale) | `#FFFDE7` | `#FBC02D` |
| Red (warn / stop) | `#FDE0E0` | `#C62828` |
| Purple | `#EDE7F6` | `#6A1B9A` |

Pattern that reads well: a zone band filled with a hue's light tint, holding **white** nodes that use that hue's **stroke**. Reserve the yellow **highlight** fill for the 1–2 nodes that matter most, so the eye lands there first.

## Label escaping (lives in `value="..."`)
- Bold = `&lt;b&gt;..&lt;/b&gt;` · line break = `&lt;br&gt;` · italic = `&lt;i&gt;..&lt;/i&gt;`.
- **Don't put literal `<`, `>`, `&` in label text.** Write words: "SHA" not "<sha>", "and" not "&". (A literal `<` needs `&amp;lt;` — not worth it.)
- Apostrophes (`'`) are fine inside the double-quoted attribute.
- **Write the file with the Write tool, never a bash heredoc.** Apostrophes and single quotes inside `$( … )` and `${VAR:?msg}` silently break shell parsing — a heredoc just trades XML escaping for shell escaping.

## Layout numbers that work
- Node height 34–70px; **40–60px gaps** between adjacent shapes.
- Zone band: leave ~20px margin around the nodes it wraps; start its label at the top-left (`verticalAlign=top`).
- Callout column: `x = (main-flow right edge) + ~60`, so notes never touch the spine.
- Page size is just a hint — draw.io auto-fits; keep coordinates positive and compact.

## Always finish by validating
```
python3 <skill-dir>/scripts/validate_drawio.py <file.drawio>
```
Fix every reported overlap / partial-zone before handing off. Long-label warnings mean: trim the text or move it to a callout.
