"""Generate the HTML preview sheet from the built SVG files."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def read_svg(rel):
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as fh:
        body = fh.read()
    body = body.replace('width="24" height="24" ', "", 1)
    return body.strip()


CSS = """
*{box-sizing:border-box}
body{margin:0;padding:40px 44px 56px;background:#fff;color:#1b1f24;
  font-family:"Segoe UI","Microsoft YaHei",system-ui,sans-serif}
h1{font-size:26px;margin:0 0 6px;letter-spacing:-0.2px}
h2{font-size:16px;margin:38px 0 14px;padding-bottom:8px;border-bottom:1px solid #e3e6ea}
p.sub{margin:0;color:#5c6570;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:10px}
.cell{border:1px solid #e6e9ed;border-radius:10px;padding:14px 8px 10px;text-align:center;
  background:#fcfcfd}
.pair{display:flex;justify-content:center;gap:14px;align-items:center;height:52px}
.pair .ln svg,.pair .fl svg{width:44px;height:44px;display:block}
.cap{font-size:11px;color:#5c6570;margin-top:8px;line-height:1.35}
.cap b{display:block;font-size:12px;color:#1b1f24;font-weight:600}
.sizes{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}
.sz{border:1px solid #e6e9ed;border-radius:10px;padding:12px 6px;text-align:center}
.sz .row{display:flex;align-items:flex-end;justify-content:center;gap:12px;height:100px}
.sz .row div{text-align:center}
.sz .row span{display:block;font-size:10px;color:#8a939d;margin-top:6px}
.dark{background:#12161c;border-radius:12px;padding:22px 24px;margin-top:8px}
.dark h2{color:#e8ecf1;border-color:#2a323c}
.dark .cell{background:#1a2028;border-color:#2b3440}
.dark .cap{color:#98a3af}
.dark .cap b{color:#e8ecf1}
.dark .sz{border-color:#2b3440}
.legend{font-size:12px;color:#5c6570;margin:6px 0 0}
.legend code{background:#f2f4f7;padding:1px 5px;border-radius:4px;font-size:11px}
"""


def cell(it, dark=False, size=44):
    ln = read_svg(it["line_file"])
    fl = read_svg(it["fill_file"])
    return ('<div class="cell"><div class="pair">'
            '<div class="ln">%s</div><div class="fl">%s</div></div>'
            '<div class="cap"><b>%s</b>ic-%s</div></div>') % (ln, fl, it["name_zh"], it["slug"])


def size_cell(it, sizes, label_size):
    ln = read_svg(it["line_file"])
    body = []
    for s in sizes:
        body.append('<div><div style="width:%dpx;height:%dpx">%s</div><span>%d</span></div>'
                    % (s, s, ln, s))
    return ('<div class="sz"><div class="row">%s</div>'
            '<div class="cap"><b>%s</b>ic-%s-line</div></div>') % ("".join(body), it["name_zh"], it["slug"])


def main():
    with open(os.path.join(ROOT, "icons", "manifest.json"), "r", encoding="utf-8") as fh:
        m = json.load(fh)
    items = m["icons"]

    sec_variants = ['<div class="grid">']
    for it in items:
        sec_variants.append(cell(it))
    sec_variants.append("</div>")

    sec_sizes = ['<div class="sizes">']
    for it in items:
        sec_sizes.append(size_cell(it, [24, 48, 96], "24"))
    sec_sizes.append("</div>")
    sec_sizes.append('<p class="legend">24 px 为交付尺寸；48 px 为 2 倍屏；96 px 为 4 倍屏放大观察，用于确认小尺寸下的笔画与留白仍然成立。</p>')

    sec_dark = ['<div class="dark" style="color:#e8ecf1"><div class="grid">']
    for it in items:
        sec_dark.append(cell(it, dark=True))
    sec_dark.append("</div></div>")

    sec_fill = ['<div class="sizes">']
    for it in items:
        fl = read_svg(it["fill_file"])
        sec_fill.append('<div class="sz"><div class="row"><div><div style="width:64px;height:64px">%s</div></div></div>'
                        '<div class="cap"><b>%s</b>ic-%s-fill</div></div>' % (fl, it["name_zh"], it["slug"]))
    sec_fill.append("</div>")

    sections = [
        ("一、24 个图标两个变体（44 px 展示）", "".join(sec_variants)),
        ("二、三种尺寸总览（24 / 48 / 96 px，线性变体）", "".join(sec_sizes)),
        ("三、深色底反色验证（currentColor 继承父级 color）", "".join(sec_dark)),
        ("四、fill 变体负形检查（64 px）", "".join(sec_fill)),
    ]
    out = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>2736 品牌图标组 · 预览总表</title><style>%s</style></head><body>" % CSS,
           "<h1>会员空间平台 · 品牌图标组（24 个业务对象 × line / fill）</h1>",
           '<p class="sub">24 px 网格 · 1.5 px 描边 · currentColor · 共 %d 个 SVG 文件。每组左为 line（线性），右为 fill（面性）。</p>' % (len(items) * 2)]
    for title, body in sections:
        out.append("<section><h2>%s</h2>%s</section>" % (title, body))
    out.append("</body></html>")
    html = "\n".join(out)
    os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
    with open(os.path.join(ROOT, "preview", "index.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    print("preview/index.html bytes: %d" % len(html.encode("utf-8")))
    print("sections: %d" % len(sections))
    return 0


if __name__ == "__main__":
    sys.exit(main())

