#!/usr/bin/env python3
"""Write a sheet of icons/map.json: the meaning, the shape and the icon of each set.

Usage: icon_map_sheet.py ANDROID OUT [--sf DIR] [MEANING...]

musicindex ADR 0148 R-UICHECK-10 item 2. ANDROID is the checkout of Rainbrook
for Android, which has the files of the Material icons. OUT is the HTML file to
write. DIR has one screenshot from the simulator for each SF Symbol, with the
name of the symbol, for example `list.bullet.png`. Linux cannot draw an SF
Symbol, so with no screenshot the sheet shows only the name in red.

With one or more meanings, the sheet has only those entries. Use this for the
new and changed entries (item 3).
"""
import argparse
import base64
import html
import json
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
import check  # noqa: E402
from preview import inner  # noqa: E402

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
STYLE = """body{font:14px Figtree,system-ui,sans-serif;margin:24px;background:#fff;color:#1d1d1f}
table{border-collapse:collapse}td,th{border-bottom:1px solid #ccc;padding:8px 14px;text-align:left}
svg,img{width:48px;height:48px;display:block;object-fit:contain}small{color:#555}.none{color:#b00020}"""


def missing(name):
    return f'<span class="none">no picture</span><br><small>{html.escape(name)}</small>'


def picture(body, name):
    return f"{body}<small>{html.escape(name)}</small>"


def vector_svg(path):
    """Change an Android vector file to SVG. The icons use only paths, fills, strokes and group translations."""
    def draw(node):
        tag = node.tag
        if tag == "group":
            x, y = (node.get(ANDROID_NS + key, "0") for key in ("translateX", "translateY"))
            return f'<g transform="translate({x} {y})">' + "".join(map(draw, node)) + "</g>"
        if tag == "path":
            fill = "currentColor" if node.get(ANDROID_NS + "fillColor") else "none"
            stroke = "currentColor" if node.get(ANDROID_NS + "strokeColor") else "none"
            width = node.get(ANDROID_NS + "strokeWidth", "0")
            data = html.escape(node.get(ANDROID_NS + "pathData"))
            return f'<path d="{data}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'
        raise ValueError(f"{path}: the script cannot draw the element {tag}")

    root = ET.parse(path).getroot()
    width, height = (root.get(ANDROID_NS + key) for key in ("viewportWidth", "viewportHeight"))
    return f'<svg viewBox="0 0 {width} {height}">' + "".join(map(draw, root)) + "</svg>"


def lucide_cell(icon):
    name = icon["lucide"]
    if not name:
        return ""
    path = os.path.join(check.ROOT, "icons", "lucide", name + ".svg")
    if not os.path.isfile(path):
        return missing(name)
    with open(path, encoding="utf-8") as f:
        body, view = inner(f.read())
    return picture(f'<svg viewBox="{view}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                   f'stroke-linejoin="round">{body}</svg>', name)


def sf_cell(icon, folder):
    name = icon["sf_symbol"] or icon.get("rainbrook_drawing")
    if not name:
        return ""
    # A drawing has a file path or a text with spaces as its name.
    path = os.path.join(folder or "", name.replace("/", "-").replace(" ", "-") + ".png")
    if not folder or not os.path.isfile(path):
        return missing(name)
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return picture(f'<img alt="" src="data:image/png;base64,{data}">', name)


def android_cell(icon, folder):
    cells = []
    for name in check.android_files(icon):
        path = os.path.join(folder, name)
        cells.append(picture(vector_svg(path), name) if os.path.isfile(path) else missing(name))
    return "".join(cells)


def main():
    parser = argparse.ArgumentParser(description="Write a sheet of icons/map.json.")
    parser.add_argument("android")
    parser.add_argument("out")
    parser.add_argument("--sf")
    parser.add_argument("meaning", nargs="*")
    args = parser.parse_args()
    folder = check.drawables(args.android)
    if not folder:
        sys.exit(f"{args.android} has no folder {check.DRAWABLES}")
    with open(check.MAP, encoding="utf-8") as f:
        icons = json.load(f)["icons"]
    unknown = set(args.meaning) - {icon["meaning"] for icon in icons}
    if unknown:
        sys.exit(f"icons/map.json has no meaning {sorted(unknown)}")
    rows = [
        f"<tr><td><b>{html.escape(icon['meaning'])}</b></td><td>{html.escape(icon['shape'])}</td>"
        f"<td>{lucide_cell(icon)}</td><td>{sf_cell(icon, args.sf)}</td><td>{android_cell(icon, folder)}</td></tr>"
        for icon in icons if not args.meaning or icon["meaning"] in args.meaning
    ]
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f'<!doctype html><meta charset="utf-8"><title>Icon map</title><style>{STYLE}</style><table>'
                "<tr><th>Meaning</th><th>Shape</th><th>Lucide</th><th>SF Symbol</th><th>Rainbrook for Android</th></tr>"
                + "\n".join(rows) + "</table>\n")
    print(f"{args.out}: {len(rows)} entries")


if __name__ == "__main__":
    main()
