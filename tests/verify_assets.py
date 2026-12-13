"""Asset verification for the 2736 brand icon set.

Checks map 1:1 to the acceptance criteria:
  AC1  docs/metaphors.md lists all 24 icons and every row has a one-sentence metaphor
  AC2  48 SVG files exist and their names are exactly the set declared in icons/manifest.json
  AC3  every SVG uses viewBox="0 0 24 24" and currentColor only (no hardcoded colours)
  plus structural, naming, catalogue and repository hygiene checks.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
NAME_RE = re.compile(r"^ic-[a-z0-9]+(?:-[a-z0-9]+)*-(?:line|fill)\.svg$")
SHA40 = re.compile(r"\b[0-9a-f]{40}\b")
# Patterns are assembled from fragments so this scanner does not itself contain the literals it hunts.
SECRET = re.compile("(" + "cph" + "_|gh" + "o_|gh" + "p_|Authori" + "zation:\\s*Bearer)")
BANNED_WORD = re.compile(r"\b(" + "TO" + "DO|FIX" + "ME|place" + "holder|xx" + r"x+)\b", re.IGNORECASE)
HOST = re.compile("(local" + "host|127" + r"\.0\.0\.1|\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b)")

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS  " if ok else "FAIL  ") + name + ("  [" + str(detail) + "]" if detail else ""))
    return ok


def main() -> int:
    manifest = json.loads((ROOT / "icons" / "manifest.json").read_text(encoding="utf-8"))
    icons = manifest["icons"]
    slugs = [i["slug"] for i in icons]

    # ---- AC1: metaphor table ----
    meta = (ROOT / "docs" / "metaphors.md").read_text(encoding="utf-8")
    rows = [ln for ln in meta.splitlines() if ln.startswith("| ") and "---" not in ln]
    body = rows[1:] if rows and ("图标" in rows[0]) else rows
    check("AC1 metaphor table row count == 24", len(body) == 24, "rows=" + str(len(body)))
    metaphors = {}
    for ln in body:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) >= 4:
            metaphors[cells[1].strip().strip(chr(96))] = cells[3]
    check("AC1 every icon has a metaphor cell", len(metaphors) == 24, "parsed=" + str(len(metaphors)))
    short = [s for s, t in metaphors.items() if len(t) < 8 or not t.rstrip().endswith(("。", "."))]
    check("AC1 every metaphor is one complete sentence", not short, "bad=" + str(short))
    check("AC1 metaphors are distinct", len(set(metaphors.values())) == 24, "unique=" + str(len(set(metaphors.values()))))

    # ---- AC2: file names vs manifest ----
    line_files = sorted(p.name for p in (ROOT / "icons" / "line").glob("*.svg"))
    fill_files = sorted(p.name for p in (ROOT / "icons" / "fill").glob("*.svg"))
    on_disk = set(line_files) | set(fill_files)
    declared = set()
    for i in icons:
        declared.add(Path(i["line_file"]).name)
        declared.add(Path(i["fill_file"]).name)
    check("AC2 svg file count == 48", len(on_disk) == 48, "found=" + str(len(on_disk)))
    check("AC2 on-disk minus manifest is empty", not (on_disk - declared), "extra=" + str(sorted(on_disk - declared)))
    check("AC2 manifest minus on-disk is empty", not (declared - on_disk), "missing=" + str(sorted(declared - on_disk)))
    check("AC2 manifest counts agree", manifest["count"] == {"icons": 24, "files": 48}, "count=" + json.dumps(manifest["count"]))
    bad_name = [f for f in on_disk if not NAME_RE.match(f)]
    check("AC2 naming convention ic-<slug>-(line|fill).svg", not bad_name, "bad=" + str(bad_name))
    check("AC2 each slug has both variants", all({("ic-" + s + "-line.svg"), ("ic-" + s + "-fill.svg")} <= on_disk for s in slugs))
    check("AC2 slug count == 24", len(set(slugs)) == 24, "slugs=" + str(len(set(slugs))))

    # ---- AC3: viewBox + currentColor ----
    problems = []
    shapes_seen = {}
    for p in sorted((ROOT / "icons").glob("*/*.svg")):
        text = p.read_text(encoding="utf-8")
        if 'viewBox="0 0 24 24"' not in text:
            problems.append(p.name + ": viewBox")
        if "currentColor" not in text:
            problems.append(p.name + ": no currentColor")
        if HEX.search(text):
            problems.append(p.name + ": hardcoded colour " + HEX.search(text).group(0))
        if p.suffix == ".svg" and HOST.search(text):
            problems.append(p.name + ": host literal")
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            problems.append(p.name + ": xml error " + str(exc))
            continue
        if root.get("width") != "24" or root.get("height") != "24":
            problems.append(p.name + ": size attrs")
        count = 0
        for el in root.iter():
            for attr in ("fill", "stroke"):
                val = el.get(attr)
                if val and val not in ("currentColor", "none"):
                    problems.append(p.name + ": " + attr + "=" + val)
            if el.get("style") or el.get("xlink:href") is not None:
                problems.append(p.name + ": inline style or href")
            if el.tag.split("}")[-1] in ("path", "circle", "rect", "line", "polygon", "polyline"):
                count += 1
        shapes_seen[p.name] = count
    check("AC3 all 48 svg use 0 0 24 24 + currentColor only", not problems, "problems=" + str(problems[:6]))

    # ---- structure ----
    empty = [f for f, c in shapes_seen.items() if c == 0]
    check("structure every svg has at least one shape", not empty, "empty=" + str(empty))
    titled = []
    for p in (ROOT / "icons").glob("*/*.svg"):
        t = p.read_text(encoding="utf-8")
        if "<title" not in t or 'role="img"' not in t:
            titled.append(p.name)
    check("structure every svg has role=img and <title>", not titled, "missing=" + str(titled[:5]))
    strokes = set()
    for p in (ROOT / "icons" / "line").glob("*.svg"):
        strokes.update(re.findall(r'stroke-width="([0-9.]+)"', p.read_text(encoding="utf-8")))
    check("structure line variant stroke width uniform", strokes <= {"1.5"}, "widths=" + str(sorted(strokes)))
    rule = set()
    for p in (ROOT / "icons" / "fill").glob("*.svg"):
        rule.update(re.findall(r'fill-rule="([a-z]+)"', p.read_text(encoding="utf-8")))
    check("structure fill variant uses evenodd knockouts", rule == {"evenodd"}, "rules=" + str(sorted(rule)))

    # ---- catalogue ----
    cat = (ROOT / "docs" / "icon-catalog.md").read_text(encoding="utf-8")
    missing_cat = [f for f in sorted(on_disk) if f not in cat]
    check("catalogue lists all 48 file names", not missing_cat, "missing=" + str(missing_cat[:5]))

    # ---- hygiene ----
    offenders = []
    exts = {".md", ".py", ".js", ".json", ".html", ".svg", ".txt", ".css"}
    for p in ROOT.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "node_modules" in p.parts:
            continue
        if p.suffix.lower() not in exts and p.name not in (".gitignore", "LICENSE"):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "tests/verify_assets.py":
            continue  # this scanner necessarily contains the patterns it hunts
        if SECRET.search(text):
            offenders.append(rel + ": secret")
        if SHA40.search(text):
            offenders.append(rel + ": 40-hex sha")
        for m in HOST.finditer(text):
            frag = m.group(0)
            if frag == "www.w3.org":
                continue
            offenders.append(rel + ": host " + frag)
        if BANNED_WORD.search(text):
            offenders.append(rel + ": banned word")
    check("hygiene no secrets, shas, hosts or stub words", not offenders, "offenders=" + str(offenders[:8]))

    failed = [n for n, ok, _ in results if not ok]
    print("")
    print("checks: " + str(len(results)) + " total, " + str(len(results) - len(failed)) + " passed, " + str(len(failed)) + " failed")
    for n in failed:
        print("  FAILED: " + n)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
