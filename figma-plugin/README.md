# Figma 插件 · 2736 图标组件生成器

`code.js` 由 `tools/build_figma_plugin.py` 生成：它把 `icons/` 下 48 个 SVG 内联进 `tools/figma_plugin_template.js` 的 `DATA` 载荷，运行时无需读取本地文件、不联网。

## 用法

1. Figma 桌面版新建设计文件；
2. 主菜单 **Plugins → Development → Import plugin from manifest…**，选择本目录的 `manifest.json`；
3. 运行插件 **2736 Icon Set Builder**。

插件在当前文件新建页面「2736 图标组件」，生成三个画板：

| 画板 | 内容 |
| --- | --- |
| `component-page-24-objects-line-fill` | 24 个组件集，每个含 `Style=line` 与 `Style=fill` 两个 24×24 变体 |
| `variants-matrix-48-line-fill` | 24 组 line / fill 实例对照，共 48 个实例 |
| `three-sizes-overview-24-48-96` | 线性图标在 24 / 48 / 96 px 三档下的总览，每档 24 个实例 |

重复运行会先清空同页内容再重建，结果幂等。

## 重新生成 code.js

```bash
python tools/build_figma_plugin.py
# 预期输出：icons injected: 24 / svg payload: <bytes> / code.js: <bytes>
```

`python tests/verify_figma_plugin.py` 会解析 `code.js` 的 `DATA` 载荷，校验 24 个图标 × 2 个变体、`viewBox="0 0 24 24"`、`currentColor`、三个画板名与 24/48/96 三档，并核对构建截图。

## 颜色说明

Figma 不支持 `currentColor`，插件把路径颜色替换为单色 `#131822`（深墨色）。导出到代码侧时以 SVG 的 `currentColor` 为准，见 `docs/icon-spec.md` 第 3 节。
