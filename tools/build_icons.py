"""Build 48 SVG icon files plus the manifest and catalog docs."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from icon_defs import ICONS  # noqa: E402

GRID = 24
STROKE = 1.5


def line_svg(icon):
    name = "ic-%s-line" % icon["slug"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        'role="img" aria-labelledby="%s-title">' % name,
        '  <title id="%s-title">%s</title>' % (name, icon["zh"]),
        '  <g fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">',
    ]
    for el in icon["line"]:
        if el["k"] == "f":
            out.append('    <path d="%s" fill="currentColor" stroke="none"/>' % el["d"])
        else:
            extra = ' stroke-opacity="0.35"' if el["k"] == "s35" else ""
            out.append('    <path d="%s"%s/>' % (el["d"], extra))
    out.append("  </g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def fill_svg(icon):
    name = "ic-%s-fill" % icon["slug"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        'role="img" aria-labelledby="%s-title">' % name,
        '  <title id="%s-title">%s</title>' % (name, icon["zh"]),
    ]
    solid = [g for g in icon["fill"] if g["k"] == "f" and g.get("o", 1.0) == 1.0]
    light = [g for g in icon["fill"] if g["k"] == "f" and g.get("o", 1.0) != 1.0]
    strokes = [g for g in icon["fill"] if g["k"] == "s"]
    if solid:
        out.append('  <g fill="currentColor" fill-rule="evenodd">')
        for g in solid:
            out.append('    <path d="%s"/>' % g["d"])
        out.append("  </g>")
    if light:
        out.append('  <g fill="currentColor" fill-rule="evenodd">')
        for g in light:
            out.append('    <path d="%s" fill-opacity="%s"/>' % (g["d"], g["o"]))
        out.append("  </g>")
    if strokes:
        out.append('  <g fill="none" stroke="currentColor" stroke-linecap="round" '
                   'stroke-linejoin="round">')
        for g in strokes:
            op = '' if g.get("o", 1.0) == 1.0 else ' stroke-opacity="%s"' % g["o"]
            out.append('    <path d="%s" stroke-width="%s"%s/>' % (g["d"], g.get("w", 2.0), op))
        out.append("  </g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    line_dir = os.path.join(ROOT, "icons", "line")
    fill_dir = os.path.join(ROOT, "icons", "fill")
    os.makedirs(line_dir, exist_ok=True)
    os.makedirs(fill_dir, exist_ok=True)
    items = []
    for icon in ICONS:
        ln = "ic-%s-line.svg" % icon["slug"]
        fl = "ic-%s-fill.svg" % icon["slug"]
        with open(os.path.join(line_dir, ln), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(line_svg(icon))
        with open(os.path.join(fill_dir, fl), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(fill_svg(icon))
        items.append({
            "slug": icon["slug"],
            "name_zh": icon["zh"],
            "name_en": icon["en"],
            "metaphor": icon["metaphor"],
            "usage": icon["usage"],
            "tags": icon["tags"],
            "line_file": "icons/line/" + ln,
            "fill_file": "icons/fill/" + fl,
        })
    manifest = {
        "name": "clawhunt-2736-brand-icon-set",
        "grid": 24,
        "stroke_width": STROKE,
        "variants": ["line", "fill"],
        "count": {"icons": len(items), "files": len(items) * 2},
        "icons": items,
    }
    with open(os.path.join(ROOT, "icons", "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    write_metaphors(items)
    write_catalog(items)
    print("icons: %d" % len(items))
    print("svg files: %d" % (len(items) * 2))
    print("manifest: icons/manifest.json")
    return 0


def write_metaphors(items):
    rows = ["# 概念 → 图形隐喻说明表", "",
            "24 个业务对象，每行一句隐喻说明；隐喻之间互不复用主体形（见 docs/icon-spec.md 第 4 节去混淆规则）。",
            "",
            "| # | 业务对象 | 图标名 | 图形隐喻 |",
            "| --- | --- | --- | --- |"]
    for i, it in enumerate(items, 1):
        rows.append("| %d | %s | `ic-%s` | %s |" % (i, it["name_zh"], it["slug"], it["metaphor"]))
    rows.append("")
    with open(os.path.join(ROOT, "docs", "metaphors.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rows))


def write_catalog(items):
    rows = ["# 图标清单表", "",
            "| # | 业务对象 | slug | line 文件 | fill 文件 | 用途映射 |",
            "| --- | --- | --- | --- | --- | --- |"]
    for i, it in enumerate(items, 1):
        rows.append("| %d | %s | `%s` | `%s` | `%s` | %s |" % (
            i, it["name_zh"], it["slug"], it["line_file"], it["fill_file"],
            "<br>".join(it["usage"])))
    rows.append("")
    with open(os.path.join(ROOT, "docs", "icon-catalog.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rows))


if __name__ == "__main__":
    sys.exit(main())
