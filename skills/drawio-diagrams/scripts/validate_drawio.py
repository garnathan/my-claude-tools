#!/usr/bin/env python3
"""Validate a .drawio diagram for the drawio-diagrams skill.

Geometry checks (fast pre-filter — they can't see rendered/wrapped text):
  1. XML is well-formed.
  2. No two CONTENT shapes overlap. (Zones/containers that fully enclose nodes
     are fine — that's their job — so they're excluded from this check.)
  3. No content shape sits only PARTIALLY inside a zone (half in / half out of a
     band is almost always a layout slip).
  4. No two zones overlap unless one fully nests inside the other.
  5. A node doesn't start in its zone's LABEL row — i.e. it's at least ~26px
     below the band top. (A band's title is part of the band cell, so the bbox
     overlap check can't catch a node colliding with it; this proximity rule
     can. This is the #1 "looks broken but checker says fine" bug.)
  6. (warning) Labels aren't overly long — supports the minimal-text rule.

The geometry checks are a pre-filter, NOT proof. Rendered text wraps and edge
labels float, which no bbox check can see. The real check is to RENDER and LOOK:
  python3 validate_drawio.py <file.drawio> --render
exports <file>.png via the draw.io desktop app (if installed) and prints its
path so you can open / Read it and eyeball the result.

Exit code is 1 if any hard problem is found; warnings alone exit 0.

Usage:  python3 validate_drawio.py <file.drawio> [--render]
"""
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ZONE_LABEL_CLEARANCE = 26  # px a node should sit below its band top to clear the title


def geom(cell):
    g = cell.find("mxGeometry")
    if g is None:
        return None
    try:
        vals = tuple(float(g.get(k, "nan")) for k in ("x", "y", "width", "height"))
    except (TypeError, ValueError):
        return None
    if any(math.isnan(v) for v in vals):  # relative edge geometry has no x/y
        return None
    return vals


def overlap_area(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ix = max(0.0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    return ix * iy


def contains(outer, inner):
    ox, oy, ow, oh = outer
    ix, iy, iw, ih = inner
    return ox <= ix and oy <= iy and ox + ow >= ix + iw and oy + oh >= iy + ih


def strip_html(value):
    s = value or ""
    s = re.sub(r"&lt;[^&]*?&gt;", " ", s)  # escaped HTML tags (&lt;b&gt; etc.)
    s = re.sub(r"<[^>]*?>", " ", s)         # raw tags, just in case
    return re.sub(r"\s+", " ", s).strip()


def label_lines(value):
    v = value or ""
    return v.count("&lt;br&gt;") + v.count("<br>") + (1 if v.strip() else 0)


def is_explicit_container(style):
    s = style or ""
    return "container=1" in s or "swimlane" in s or "group" in s


def find_drawio():
    for p in (
        "/Applications/draw.io.app/Contents/MacOS/draw.io",
        "/Applications/drawio.app/Contents/MacOS/drawio",
    ):
        if os.path.exists(p):
            return p
    return shutil.which("drawio")


def render(path):
    binary = find_drawio()
    if not binary:
        print("⚠️  draw.io desktop app not found — can't auto-render. "
              "Open the file in the draw.io VS Code extension / app to eyeball it.")
        return
    out = os.path.splitext(path)[0] + ".png"
    try:
        subprocess.run(
            [binary, "--export", "--format", "png", "--scale", "2", "--border", "12",
             "--output", out, path],
            check=True, capture_output=True, timeout=120,
        )
        print(f"🖼  rendered → {out}    (open / Read it to eyeball the layout — the real check)")
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as e:
        print(f"⚠️  render failed: {e}")


def main(path, do_render):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        print(f"❌ malformed XML: {e}")
        return 1
    except FileNotFoundError:
        print(f"❌ file not found: {path}")
        return 1

    verts = []
    for c in root.findall(".//mxCell"):
        if c.get("vertex") == "1":
            g = geom(c)
            if g is not None:
                verts.append(
                    {"id": c.get("id"), "g": g, "style": c.get("style", "") or "",
                     "value": c.get("value", "") or ""}
                )

    # A vertex is a container if explicitly one, or if it fully encloses another
    # vertex (how a background zone band behaves).
    for v in verts:
        encloses = any(w is not v and contains(v["g"], w["g"]) for w in verts)
        v["container"] = is_explicit_container(v["style"]) or encloses

    content = [v for v in verts if not v["container"]]
    zones = [v for v in verts if v["container"]]
    problems = []
    warnings = []

    # 2. content vs content
    for i in range(len(content)):
        for j in range(i + 1, len(content)):
            if overlap_area(content[i]["g"], content[j]["g"]) > 1.0:
                problems.append(f"overlap: '{content[i]['id']}' ⨉ '{content[j]['id']}'")

    for z in zones:
        for v in content:
            a = overlap_area(z["g"], v["g"])
            if a > 1.0 and not contains(z["g"], v["g"]):
                # 3. content partly inside a zone
                problems.append(f"partly outside zone: '{v['id']}' not fully inside '{z['id']}'")
            elif contains(z["g"], v["g"]) and strip_html(z["value"]):
                # 5. node sitting in the zone's title row
                gap = v["g"][1] - z["g"][1]
                if gap < ZONE_LABEL_CLEARANCE:
                    problems.append(
                        f"title collision: '{v['id']}' starts only {int(gap)}px below "
                        f"labelled zone '{z['id']}' — move it ≥{ZONE_LABEL_CLEARANCE}px down")

    # 4. overlapping (non-nested) zones
    for i in range(len(zones)):
        for j in range(i + 1, len(zones)):
            a = overlap_area(zones[i]["g"], zones[j]["g"])
            if a > 1.0 and not contains(zones[i]["g"], zones[j]["g"]) and not contains(zones[j]["g"], zones[i]["g"]):
                problems.append(f"overlapping zones: '{zones[i]['id']}' ⨉ '{zones[j]['id']}'")

    # 6. verbose labels (warning)
    for v in verts:
        txt = strip_html(v["value"])
        lines = label_lines(v["value"])
        if len(txt) > 120 or lines > 4:
            warnings.append(f"verbose label '{v['id']}': {len(txt)} chars / {lines} lines — trim or move to a callout")

    print(f"shapes: {len(verts)} ({len(content)} content, {len(zones)} zones/containers)")
    if problems:
        print("❌ layout problems:")
        for p in problems:
            print("   -", p)
    else:
        print("✅ geometry clean: no overlaps, no title collisions, nodes inside their zones")
    if warnings:
        print("⚠️  text warnings:")
        for w in warnings:
            print("   -", w)
    print("ℹ️  geometry is a pre-filter; render + eyeball for wrapped-text / edge-label overlaps"
          + (" (use --render)" if not do_render else ""))
    if do_render:
        render(path)
    return 1 if problems else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--render"]
    render_flag = "--render" in sys.argv[1:]
    if len(args) != 1:
        print("usage: validate_drawio.py <file.drawio> [--render]")
        sys.exit(2)
    sys.exit(main(args[0], render_flag))
