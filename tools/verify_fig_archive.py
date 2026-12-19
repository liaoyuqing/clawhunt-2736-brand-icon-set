#!/usr/bin/env python3
"""Zero-dependency (Python stdlib only) check of the .fig archive identity + snapshot integrity.

Run:  python tools/verify_fig_archive.py
Paths are relative to the repository root (parent of this tools/ directory).

What this script checks WITHOUT installing anything:
  * the .fig file bytes / SHA-256, its ZIP member names, sizes and SHA-256;
  * the canvas.fig fig-kiwi header (prelude + little-endian version 101);
  * thumbnail.png signature, chunk walk and IHDR dimensions (410 x 512);
  * docs/checks/figma-structure.json (the semantic snapshot produced by the pinned
    parsers) against expected counts and against icons/manifest.json,
    package.json and package-lock.json.

What it does NOT do: decode the fig-kiwi scene graph. That decode is done by
openfig-core 0.4.1 and @open-pencil/cli 0.18.0 (both independent open-source
parsers, neither is a Figma validator). Install them with "npm ci" and regenerate
the snapshot with "npm run snapshot:fig". These checks cannot prove that Figma
Desktop opens the file; they prove the committed bytes and the metadata agree.
"""
import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figma" / "2736-brand-icon-components.fig"
SNAP = ROOT / "docs" / "checks" / "figma-structure.json"
MANIFEST = ROOT / "icons" / "manifest.json"
PKG = ROOT / "package.json"
LOCK = ROOT / "package-lock.json"

EXPECTED_FILE_BYTES = 150358
EXPECTED_FILE_SHA256 = "2f7ad58c7faca16c84b5a3c5448737705857ec50c6678d90ee5cdfa8a24f475c"
EXPECTED_MEMBERS = {
    "canvas.fig": (103813, "ec809b4b272396a53ffef7cd7e8e86eb19573f00bec72654fe145e1813083c84"),
    "meta.json": (314, "75d61a77d191ddb67bd96dbc890f77d191c0c95038c9f948b21261ba6bcb529e"),
    "thumbnail.png": (45980, "0f219704f96c5f339a3b27bc54b77b194f76aec34d99176fe9f3a642da79d5ac"),
}
EXPECTED_PAGE = "2736 \u56fe\u6807\u7ec4\u4ef6"
EXPECTED_ARTBOARDS = [
    ("component-page-24-objects-line-fill", 1760, 760, "FRAME"),
    ("variants-matrix-48-line-fill", 1760, 560, "FRAME"),
    ("three-sizes-overview-24-48-96", 1760, 720, "FRAME"),
]
EXPECTED_INSTANCES = {
    "component-page-24-objects-line-fill": (0, {}),
    "variants-matrix-48-line-fill": (48, {"24x24": 48}),
    "three-sizes-overview-24-48-96": (72, {"24x24": 24, "48x48": 24, "96x96": 24}),
}
EXPECTED_SCENE_TYPES = {"COMPONENT": 48, "COMPONENT_SET": 24, "FRAME": 171, "GROUP": 176, "INSTANCE": 120, "TEXT": 103, "VECTOR": 657}
EXPECTED_STORED_TYPES = {"CANVAS": 2, "DOCUMENT": 1, "FRAME": 127, "INSTANCE": 120, "SYMBOL": 48, "TEXT": 103, "VECTOR": 177}
EXPECTED_PINS = {"@open-pencil/cli": "0.18.0", "openfig-core": "0.4.1"}

RESULTS = []


def check(ok, label, detail=""):
    """Record one assertion and print a PASS/FAIL line."""
    RESULTS.append(bool(ok))
    tail = (" | " + detail) if detail else ""
    print(("PASS " if ok else "FAIL ") + label + tail)
    return bool(ok)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def png_info(data):
    """Walk PNG chunks; return (width, height, chunk_count) or None."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, chunks, width, height = 8, [], None, None
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        chunks.append(kind)
        if kind == b"IHDR":
            width, height = struct.unpack(">II", data[pos + 8:pos + 16])
        pos += 12 + length
    if pos != len(data) or not chunks or chunks[-1] != b"IEND":
        return None
    return width, height, len(chunks)


def main():
    if not FIG.is_file():
        print("FAIL .fig file missing: " + str(FIG))
        return 1
    fig_bytes = FIG.read_bytes()
    actual_sha = sha256(fig_bytes)
    check(len(fig_bytes) == EXPECTED_FILE_BYTES, ".fig bytes == 150358", str(len(fig_bytes)))
    check(actual_sha == EXPECTED_FILE_SHA256, ".fig sha256 matches expected", actual_sha)

    # ---- 1. ZIP container: members, sizes, hashes -----------------------
    with zipfile.ZipFile(FIG) as zf:
        names = zf.namelist()
        check(len(names) == 3 and set(names) == set(EXPECTED_MEMBERS),
              "ZIP contains exactly canvas.fig + meta.json + thumbnail.png", ",".join(names))
        members = {}
        for name, (size, digest) in EXPECTED_MEMBERS.items():
            payload = zf.read(name)
            members[name] = payload
            check(len(payload) == size and zf.getinfo(name).file_size == size,
                  "member bytes " + name, str(len(payload)))
            check(sha256(payload) == digest, "member sha256 " + name, sha256(payload))

    # ---- 2. canvas.fig header + thumbnail.png + meta.json ---------------
    canvas = members.get("canvas.fig", b"")
    prelude = canvas[:8]
    version = struct.unpack("<I", canvas[8:12])[0] if len(canvas) >= 12 else None
    check(prelude == b"fig-kiwi" and version == 101,
          "canvas.fig header prelude=fig-kiwi version=101 (uint32 LE)",
          "prelude=" + repr(prelude) + " version=" + str(version))

    png = png_info(members.get("thumbnail.png", b""))
    check(png is not None and png[0] == 410 and png[1] == 512,
          "thumbnail.png valid PNG chunk walk, IHDR 410x512",
          "None" if png is None else str(png[0]) + "x" + str(png[1]) + " chunks=" + str(png[2]))

    meta = json.loads(members.get("meta.json", b"{}").decode("utf-8"))
    thumb = meta.get("client_meta", {}).get("thumbnail_size", {})
    check(thumb.get("width") == 410 and thumb.get("height") == 512,
          "meta.json thumbnail_size agrees with PNG 410x512", json.dumps(thumb, sort_keys=True))

    # ---- 3. Snapshot is bound to this exact .fig ------------------------
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    check(snap.get("schema") == "2736-fig-structure/1", "snapshot schema", str(snap.get("schema")))
    src = snap["source"]
    check(src["sha256"] == actual_sha and src["bytes"] == len(fig_bytes),
          "snapshot source.sha256/bytes == actual .fig", src["sha256"][:16] + "... " + str(src["bytes"]))
    check(snap.get("page", {}).get("name") == EXPECTED_PAGE, "snapshot page name is the 2736 icon page", "1 page")

    # ---- 4. Pinned parsers: package.json == package-lock == snapshot ----
    pkg = json.loads(PKG.read_text(encoding="utf-8"))
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    pins = pkg.get("devDependencies", {})
    check(pins == EXPECTED_PINS, "package.json devDependencies pin exact versions", json.dumps(pins, sort_keys=True))
    for name, ver in EXPECTED_PINS.items():
        ent = lock.get("packages", {}).get("node_modules/" + name, {})
        ok = ent.get("version") == ver and str(ent.get("integrity", "")).startswith("sha512-")
        check(ok, "package-lock pins " + name + "@" + ver + " with sha512 integrity", str(ent.get("version")))
    parsers = snap.get("parsers", {})
    scene_p = parsers.get("scene", {})
    stored_p = parsers.get("stored", {})
    check(scene_p.get("package") == "@open-pencil/cli" and scene_p.get("version") == pins.get("@open-pencil/cli"),
          "snapshot scene parser == pinned @open-pencil/cli", str(scene_p.get("version")))
    check(stored_p.get("package") == "openfig-core" and stored_p.get("version") == pins.get("openfig-core"),
          "snapshot stored-node parser == pinned openfig-core", str(stored_p.get("version")))
    check(scene_p.get("official") is False and stored_p.get("official") is False,
          "both parsers self-declare official=false (not a Figma validator)")

    # ---- 5. Semantic snapshot: artboards, sizes, instances --------------
    actual_boards = [(b["name"], b["width"], b["height"], b["type"]) for b in snap["artboards"]]
    check(actual_boards == EXPECTED_ARTBOARDS, "3 artboards names / sizes / FRAME type match expected",
          ", ".join(b[0] + "=" + str(b[1]) + "x" + str(b[2]) for b in actual_boards))
    total_instances = 0
    for board in snap["artboards"]:
        exp = EXPECTED_INSTANCES.get(board["name"])
        total_instances += board["instanceCount"]
        ok = exp is not None and board["instanceCount"] == exp[0] and board["instanceDims"] == exp[1]
        check(ok, "instances on " + board["name"], str(board["instanceCount"]) + " " + json.dumps(board["instanceDims"], sort_keys=True))
    check(total_instances == 120, "instance total == 48 matrix + 72 three-size == 120", str(total_instances))

    # ---- 6. Semantic snapshot: 24 component sets x Style=line/fill ------
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    icons = manifest.get("icons", [])
    expected_names = ["ic-" + i["slug"] for i in icons]
    cnt = manifest.get("count", {})
    check(len(icons) == 24 and cnt.get("icons") == 24 and manifest.get("variants") == ["line", "fill"],
          "manifest declares 24 icons x line/fill", "icons=" + str(len(icons)))
    sets = snap["componentSets"]
    items = sets["items"]
    check(sets["count"] == 24 and len(items) == 24, "snapshot has 24 component sets", str(len(items)))
    check([s["name"] for s in items] == expected_names,
          "component set names == manifest order (ic-<slug>, 24/24)", "matches=" + str(sum(1 for s in items if s["name"] in expected_names)) + "/24")
    bad = []
    for s in items:
        variants = s.get("variants", [])
        names2 = sorted(v.get("name", "") for v in variants)
        ok = (s.get("width") == 24 and s.get("height") == 24 and len(variants) == 2
              and names2 == ["Style=fill", "Style=line"]
              and all(v.get("type") == "COMPONENT" and v.get("width") == 24 and v.get("height") == 24 for v in variants))
        if not ok:
            bad.append(s.get("name"))
    check(not bad and sets.get("allHaveStyleLineAndFill") is True,
          "every set has exactly 2 COMPONENT variants Style=line + Style=fill at 24x24", "good=" + str(24 - len(bad)) + "/24 bad=" + str(bad))
    variant_total = sum(len(s.get("variants", [])) for s in items)
    check(variant_total == 48 and snap["sceneCounts"]["types"].get("COMPONENT") == 48,
          "variant components total == 48", "variants=" + str(variant_total))

    # ---- 7. Scene tree counts and stored node counts --------------------
    check(snap["sceneCounts"]["totalNodes"] == 1299, "scene tree totalNodes == 1299", str(snap["sceneCounts"]["totalNodes"]))
    check(snap["sceneCounts"]["types"] == EXPECTED_SCENE_TYPES, "scene types == expected (COMPONENT_SET 24 / COMPONENT 48 / INSTANCE 120 ...)",
          json.dumps(snap["sceneCounts"]["types"], sort_keys=True))
    stored = snap["storedCounts"]
    check(stored["header"] == {"prelude": "fig-kiwi", "version": 101},
          "storedCounts.header agrees with canvas.fig binary header", json.dumps(stored["header"], sort_keys=True))
    check(stored["nodes"] == 578 and stored["types"] == EXPECTED_STORED_TYPES,
          "stored nodes (no instance expansion) == 578 with expected type split", json.dumps(stored["types"], sort_keys=True))

    passed = sum(1 for r in RESULTS if r)
    print("summary: " + str(passed) + "/" + str(len(RESULTS)) + " passed, " + str(len(RESULTS) - passed) + " failed")
    print("note: stdlib check of container/hash/snapshot integrity; semantic decode from pinned openfig-core 0.4.1 and @open-pencil/cli 0.18.0; not a Figma validator")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
