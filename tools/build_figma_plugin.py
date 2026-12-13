"""Injects the 48 generated SVGs plus labels into the Figma plugin bundle."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import icon_defs  # noqa: E402


def main() -> int:
    order = [i["slug"] for i in icon_defs.ICONS]
    data = {"order": order, "icons": {}}
    missing = []
    for item in icon_defs.ICONS:
        slug = item["slug"]
        entry = {"zh": item["zh"], "line": "", "fill": ""}
        for variant in ("line", "fill"):
            p = ROOT / "icons" / variant / f"ic-{slug}-{variant}.svg"
            if not p.exists():
                missing.append(str(p))
                continue
            entry[variant] = p.read_text(encoding="utf-8").strip()
        data["icons"][slug] = entry
    if missing:
        print("MISSING: " + ", ".join(missing))
        return 1

    template = (ROOT / "tools" / "figma_plugin_template.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    code = template.replace("/*__DATA__*/", payload, 1)
    if "/*__DATA__*/" in code:
        print("ERROR: DATA marker still present")
        return 1
    out = ROOT / "figma-plugin" / "code.js"
    out.write_text(code, encoding="utf-8")
    size = out.stat().st_size
    print(f"icons injected: {len(data['icons'])}")
    print(f"svg payload bytes: {sum(len(e['line']) + len(e['fill']) for e in data['icons'].values())}")
    print(f"code.js: {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
