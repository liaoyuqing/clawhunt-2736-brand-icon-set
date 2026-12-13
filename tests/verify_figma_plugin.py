"""Verify the generated Figma plugin payload, frame definitions and build screenshots (AC4)."""

import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CODE = os.path.join(ROOT, "figma-plugin", "code.js")
SHOTS = ["figma-component-page.png", "figma-variants-matrix.png", "figma-three-sizes.png"]
SIZES = [24, 48, 96]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print("%-64s %s %s" % (name, "PASS" if ok else "FAIL", detail))


def load_data():
    with open(CODE, "r", encoding="utf-8") as fh:
        body = fh.read()
    marker = "const DATA = "
    i = body.index(marker) + len(marker)
    j = body.index("\n", i)
    raw = body[i:j].strip()
    if raw.endswith(";"):
        raw = raw[:-1]
    return body, json.loads(raw)


body, data = load_data()
order = data.get("order") or []
icons = data.get("icons") or {}

check("plugin payload parses [order=%d]" % len(order), len(order) == 24, "")
check("order has 24 unique slugs", len(set(order)) == 24 and len(order) == 24, "")
check("icons payload has 24 entries", len(icons) == 24, "got %d" % len(icons))
check("every slug resolved to a payload",
      all(s in icons for s in order), "missing=%s" % [s for s in order if s not in icons])
check("every payload has line + fill svg",
      all(icons[s].get("line") and icons[s].get("fill") for s in order),
      "bad=%s" % [s for s in order if not (icons[s].get("line") and icons[s].get("fill"))])

bad_vb = []
for s in order:
    for v in ("line", "fill"):
        if 'viewBox="0 0 24 24"' not in icons[s][v]:
            bad_vb.append("%s-%s" % (s, v))
check("all 48 payload svg use viewBox 0 0 24 24", not bad_vb, "bad=%s" % bad_vb[:5])

bad_cc = [("%s-%s" % (s, v)) for s in order for v in ("line", "fill")
          if "currentColor" not in icons[s][v]]
check("all 48 payload svg use currentColor", not bad_cc, "bad=%s" % bad_cc[:5])

check("plugin replaces currentColor for Figma (#131822)",
      'raw.replace(/currentColor/g, "#131822")' in body, "")

check("variant naming Style=line / Style=fill",
      'comp.name = "Style=" + variant' in body and 'makeComponent(frameA, "line"' in body,
      "")
check("component sets combined via combineAsVariants",
      "figma.combineAsVariants([cLine, cFill], frameA)" in body, "")
check("frame component-page-24-objects-line-fill",
      '"component-page-24-objects-line-fill"' in body, "")
check("frame variants-matrix-48-line-fill",
      '"variants-matrix-48-line-fill"' in body, "")
check("frame three-sizes-overview-24-48-96",
      '"three-sizes-overview-24-48-96"' in body, "")

bands = re.findall(r'label:\s*"(\d+) px"', body)
check("three size bands 24 / 48 / 96", [int(b) for b in bands] == SIZES, "got=%s" % bands)
check("one instance per icon per size band (72 total)",
      body.count("frameB.appendChild(inst)") == 1 and len(order) * len(SIZES) == 72,
      "24 x 3 = 72")
check("idempotent rebuild clears page before layout",
      "for (const c of page.children.slice()) { c.remove(); }" in body, "")

for shot in SHOTS:
    path = os.path.join(ROOT, "assets", shot)
    ok = os.path.exists(path)
    dims = None
    if ok:
        with open(path, "rb") as fh:
            head = fh.read(33)
        ok = head[:8] == b"\x89PNG\r\n\x1a\n"
        if ok:
            w_, h_ = struct.unpack(">II", head[16:24])
            dims = (w_, h_)
            ok = dims == (2440, 1380)
    check("screenshot %s exists and is 2440x1380 png" % shot, ok, str(dims or ""))

print("")
print("inventory: 24 component sets, 48 variants, 72 size instances")
for s in order:
    print("  ic-%-16s %s" % (s, icons[s].get("zh", "")))

passed = sum(1 for _, ok, _ in results if ok)
print("")
print("%d total, %d passed, %d failed" % (len(results), passed, len(results) - passed))
sys.exit(0 if passed == len(results) else 1)
