# 2736 会员空间平台 · 品牌图标组（24 个业务对象 × line / fill）

24 个业务对象图标，每个对象两套风格变体：线性 `ic-<slug>-line` 与面性 `ic-<slug>-fill`，合计 **48 个 SVG**。
全部使用 **24 px 网格**、线性变体 **1.5 px 描边**、颜色只用 **currentColor**；另附概念→图形隐喻说明表、图标清单表、Figma 组件页（24 个组件 × 2 个变体）与三种尺寸总览图。

## 1. 交付物清单

| 交付物 | 位置 | 规模 |
| --- | --- | --- |
| 图形隐喻说明表（24 条，每条一句） | `docs/metaphors.md` | 24 行 |
| 图标清单表（中英文名、slug、两个文件、三处用途） | `docs/icon-catalog.md` | 24 行 / 48 个文件名 |
| 图标设计规范（网格、线宽、去混淆规则） | `docs/icon-spec.md` | 8 节 |
| 线性 SVG | `icons/line/ic-<slug>-line.svg` | 24 个 |
| 面性 SVG | `icons/fill/ic-<slug>-fill.svg` | 24 个 |
| 机器可读清单 | `icons/manifest.json` | 24 条记录 |
| **Figma 源文件** | `figma/2736-brand-icon-components.fig` | 150358 字节；1 页，24 组件集（line / fill 双变体）+ 3 个画板 |
| Figma 组件生成插件（可选重建） | `figma-plugin/{manifest.json,code.js}` | 24 组件集 + 3 个画板 |
| Figma 组件页 / 变体对照 / 三种尺寸总览 截图 | `assets/figma-*.png` | 3 张，2440×1380 |
| 浏览器预览总表 | `preview/index.html` | 自包含，直接双击打开 |
| 验收脚本与日志 | `tests/`、`docs/checks/` | 2 个脚本，9 份实跑日志（含 `figma-file.log`） |

## 2. 环境与依赖

- Python **3.9+**，只用标准库（`json` / `re` / `pathlib` / `xml.etree`），无第三方包、无虚拟环境要求。
- 浏览器（仅用于打开 `preview/index.html` 目视核对）。
- Figma **桌面版**（打开 `.fig` 源文件或重建组件页时需要）。`figma/` 源文件、插件源码均随仓库，不依赖任何在线库或网络接口。
可选：Node.js 18+ 与 npm，仅在复现 `.fig` 结构校验（第 3 节「复现 `.fig` 结构校验」）时需要；48 个 SVG 的构建与验收脚本只用 Python 标准库。
- 不联网、不读写数据库、不调用任何外部服务；仓库内无凭据、无账号信息。

## 3. 运行与测试

```bash
# 1) 生成 48 个 SVG、manifest 与两份表（幂等，重跑结果一致）
python tools/build_icons.py
# 预期：icons: 24 / svg files: 48 / manifest: icons/manifest.json

# 2) 验收脚本：AC1–AC3 + 结构/清单/卫生共 18 项
python tests/verify_assets.py
# 预期：18 total, 18 passed, 0 failed；进程退出码 0

# 3) 生成自包含预览页
python tools/build_preview.py
# 预期：写出 preview/index.html（约 140 KB）

# 4) 把 48 个 SVG 注入 Figma 插件
python tools/build_figma_plugin.py
# 预期：icons injected: 24 / code.js 约 41 KB
```

Windows 下 `python` 若指向 3.11+ 可直接运行；脚本内路径全部相对仓库根目录，不写绝对路径。

### 用 Figma 打开 `.fig` 源文件

```text
Figma 桌面版 → File → Open file…（或 Import…）→ 选择仓库内 figma/2736-brand-icon-components.fig
```

`.fig` 内只有 1 页「2736 图标组件」，含 3 个顶层画板（结构见 `docs/checks/figma-file.log`）：

1. `component-page-24-objects-line-fill`（1760×760）：24 个组件集 `ic-<slug>`，每个组件集的 `Style` 属性含 `line` 与 `fill` 两个变体；
2. `variants-matrix-48-line-fill`（1760×560）：24 组 × line / fill 两个实例（48 个实例）的对照；
3. `three-sizes-overview-24-48-96`（1760×720）：24 / 48 / 96 px 三档尺寸总览（每档 24 个实例，共 72 个实例）。

结构解析结果：`COMPONENT_SET` 24、`COMPONENT` 48、`INSTANCE` 120（48 + 72）、`TEXT` 103，字体 Noto Sans SC；以上由 OpenPencil CLI 对 `.fig` 文件解析得出，未在 Figma Desktop 中实际打开验证。

### 复现 `.fig` 结构校验（独立工具，可复现）

- **工具来源**：`@open-pencil/cli` 0.18.0 是开源 OpenPencil 项目的 npm 包（项目仓库 <https://github.com/open-pencil/open-pencil>，包内可执行文件名为 `openpencil`）。`npm view @open-pencil/cli@0.18.0 version homepage repository.url` 实测输出：`version = '0.18.0'`、`homepage = 'https://github.com/open-pencil/open-pencil#readme'`、`repository.url = 'git+https://github.com/open-pencil/open-pencil.git'`。它是独立的 `fig-kiwi` 文件解析器，**不是 Figma 官方校验器**，也不代表已在 Figma Desktop 中打开验证。
- **安装方式（任选其一）**：`npm install @open-pencil/cli@0.18.0` 后运行 `npx openpencil …`；或不安装，直接用 `npx --yes @open-pencil/cli@0.18.0 …`。需要 Node.js 18+ 与可访问 npm 源。
- **两条实测命令**（在仓库根目录运行，均退出码 0，完整输出见 `docs/checks/figma-file.log`）：

  ```bash
  npx --yes @open-pencil/cli@0.18.0 info figma/2736-brand-icon-components.fig --json
  npx --yes @open-pencil/cli@0.18.0 query figma/2736-brand-icon-components.fig //COMPONENT_SET --limit=100 --json
  ```

  `info` 输出 1 页、`totalNodes: 1299`、`types`（FRAME 171 / TEXT 103 / COMPONENT_SET 24 / COMPONENT 48 / GROUP 176 / VECTOR 657 / INSTANCE 120）、字体 `Noto Sans SC`；`query` 返回 `count: 24` 个 `COMPONENT_SET`。逐组件集 `Style=[line, fill]` 与 2 个子变体的校验（24/24）见日志。
- **字节与节点口径（为什么不是「150358 字节里存了 1299 个节点」）**：`.fig` 是 ZIP 容器，共 150358 字节，成员为 `canvas.fig`（103813 字节，未压缩存储）、`thumbnail.png`（45980 字节，未压缩）与 `meta.json`（314 字节，压缩后 203 字节）。`canvas.fig` 是 `fig-kiwi` version 101 的二进制画布数据。`openpencil info` 的 `totalNodes: 1299` 是 `get_document_info` 从每个页面的子节点递归遍历场景图得到的计数（不把页面/DOCUMENT 节点计入）：其中 575 个对应文件内实际存储的非容器节点，另外 724 个是 120 个 `INSTANCE` 节点展开后的子树节点（`npx --yes @open-pencil/cli@0.18.0 tree figma/2736-brand-icon-components.fig --json` 实测：实例下 FRAME 120、GROUP 124、VECTOR 480）。若只数文件内**实际存储**的节点（不做实例展开，含 DOCUMENT/CANVAS），用 `openfig-core` 0.4.1（npm 包，<https://github.com/OpenFig-org/openfig-core>）解析得到 **578** 个：DOCUMENT 1 / CANVAS 2 / FRAME 127 / TEXT 103 / INSTANCE 120 / SYMBOL 48 / VECTOR 177（类型映射与 OpenPencil 不同：存储层的 SYMBOL 48 对应场景图的 COMPONENT 48）。
- **复现 578 与 ZIP 成员**：

  ```bash
  npm install --no-save --no-package-lock openfig-core@0.4.1
  node tools/fig_structure_audit.mjs figma/2736-brand-icon-components.fig
  python -c "import zipfile; [print(i.filename, i.file_size, i.compress_size) for i in zipfile.ZipFile('figma/2736-brand-icon-components.fig').infolist()]"
  ```

  `tools/fig_structure_audit.mjs` 只读 `.fig` 并打印 `header`、`storedNodes` 与各类型计数；安装依赖时 `node_modules/` 已被 `.gitignore` 忽略，不会进入仓库。

### 在 Figma 中重建组件页

```text
Figma 桌面版 → 新建设计文件 → 右侧主菜单 Plugins → Development → Import plugin from manifest…
选择仓库内的 figma-plugin/manifest.json → 运行插件 “2736 Icon Set Builder”
```
插件在当前文件中新建页面「2736 图标组件」并生成三个画板（重复运行会先清空同页内容，结果幂等）：

1. `component-page-24-objects-line-fill`：24 个组件集，每个组件集含 `Style=line` 与 `Style=fill` 两个变体；
2. `variants-matrix-48-line-fill`：48 个实例的变体对照（左 line / 右 fill），用于目视确认两套风格同源；
3. `three-sizes-overview-24-48-96`：24 个线性图标在 24 / 48 / 96 px 三档下的总览。

Figma 不支持 `currentColor`，插件按规范把路径颜色绑定为单色 `#131822`；交付到代码侧时以 SVG 中的 `currentColor` 为准（`docs/icon-spec.md` 第 3 节）。

## 4. 验收标准逐条证据

### AC1 隐喻说明表覆盖 24 个图标，每项有一句隐喻说明

- 入口：`docs/metaphors.md`（由 `tools/build_icons.py` 从 `tools/icon_defs.py` 生成）。
- 实测：`python tests/verify_assets.py` 前 4 项检查，`rows=24`、`parsed=24`、每句以句号收尾、24 条互不相同，全部 PASS（`docs/checks/verify-assets.log`）。
- 示例：资源对接 = 两个圆节点由一条横线相连；合同 = 文档页右下压一枚圆形印章；租约 = 文档页旁放一把钥匙。

### AC2 交付 48 个 SVG，文件名与清单表一一对应（脚本比对，差集为空）

- 入口：`icons/line/`、`icons/fill/`、`icons/manifest.json`。
- 操作：`python tests/verify_assets.py` 用集合差比对磁盘与清单。
- 实测：`svg file count == 48`、`on-disk minus manifest is empty [extra=[]]`、`manifest minus on-disk is empty [missing=[]]`、`naming convention ic-<slug>-(line|fill).svg [bad=[]]`，4 项均 PASS。
- 命名规则：`ic-<slug>-line.svg` / `ic-<slug>-fill.svg`，slug 全小写、连字符分隔。

### AC3 所有 SVG 的 viewBox 为 0 0 24 24 且颜色为 currentColor

- 操作：`python tests/verify_assets.py` 逐个解析 48 个文件（文本检索 + XML 解析双路）。
- 实测：`AC3 all 48 svg use 0 0 24 24 + currentColor only [problems=[]]` PASS；同时校验 `width/height="24"`、无写死十六进制色值、`fill`/`stroke` 只允许 `currentColor` 或 `none`、线性变体描边统一 1.5、面性变体使用 `fill-rule="evenodd"` 负形。

### AC4 Figma 中 24 个组件都有 line 与 fill 两个变体，并附三种尺寸总览图

- 入口：**Figma 源文件 `figma/2736-brand-icon-components.fig`**（可直接用 Figma 桌面版打开/导入）；另有插件源码 `figma-plugin/`（可选重建）与构建截图 `assets/figma-*.png`。
- 操作：Figma 桌面版 File → Open file… 选择 `.fig`；或用第 3 节的插件步骤在 Figma 中重建同一页面。
- 实测证据：
  - `figma/2736-brand-icon-components.fig`（150358 字节）：1 页「2736 图标组件」，`component-page-24-objects-line-fill` 画板内 24 个组件集 `ic-<slug>`，每个组件集 `Style` 属性含 `line` / `fill` 两个变体（48 个变体组件）；
  - 同文件 `variants-matrix-48-line-fill` 画板：24 组变体对照共 48 个实例；`three-sizes-overview-24-48-96` 画板：24 / 48 / 96 px 三档，每档 24 个线性图标，共 72 个实例；全文件 120 个实例；
  - `docs/checks/figma-file.log`：OpenPencil CLI 对 `.fig` 的结构解析（1 页、1299 个场景图遍历节点、COMPONENT_SET 24 / COMPONENT 48 / INSTANCE 120 / TEXT 103，字体 Noto Sans SC，三画板 1760×760、1760×560、1760×720）与逐组件集 `Style=[line, fill]` 校验 24/24；同一日志另记 ZIP 成员、npm 包元数据、两条 `npx` 命令实测输出，以及 `openfig-core` 解析的 578 个存储节点；该结果为独立解析器对文件结构的校验，未在 Figma Desktop 中实际打开验证；
  - `assets/figma-component-page.png`（组件页，左侧图层树可见 `fill` / `line` 变体子节点）、`assets/figma-variants-matrix.png`（48 实例对照）、`assets/figma-three-sizes.png`（三种尺寸总览整板）：插件运行截图；
  - `python tests/verify_figma_plugin.py` 校验插件载荷与画板定义（24 组件、48 变体、3 个画板、24/48/96 三档），并核对 3 张截图存在且为 2440×1380 PNG。
- 插件构建数字：24 个组件集、48 个变体组件、72 个尺寸实例（24 图标 × 3 档）。

## 5. 目录结构

```text
icons/            line/ fill/ 各 24 个 SVG + manifest.json
docs/             metaphors.md（隐喻表） icon-catalog.md（清单表） icon-spec.md（规范） checks/（实跑日志）
figma/            2736-brand-icon-components.fig（Figma 源文件：1 页，24 组件集 × line/fill，3 画板）
figma-plugin/     manifest.json + code.js（含 48 个 SVG 内联载荷，可选重建）
tools/            build_icons.py icon_defs.py svgkit.py build_preview.py build_figma_plugin.py figma_plugin_template.js
                  fig_structure_audit.mjs（可选：用 openfig-core 复现 .fig 存储节点计数）
tests/            verify_assets.py（AC1–AC3 + 结构/清单/卫生） verify_figma_plugin.py（AC4 插件载荷与截图）
preview/          index.html（自包含预览，含三档尺寸与深色底对照）
assets/           figma-*.png（组件页 / 变体对照 / 三种尺寸） icon-set-*.png（总览渲染）
```

## 6. 设计要点

- **一套几何、两种表达**：每个图标只在 `tools/icon_defs.py` 里描述一次路径，`-line` 按 1.5 px 描边输出，`-fill` 用同一组轮廓做实心并挖负形，因此两套变体的位置与比例天然一致。
- **隐喻互不混淆**：合同（文档 + 圆印章）/ 租约（文档 + 钥匙）/ 知识库文档（摊开的书）三种文档类图形主体轮廓完全不同；两个 AI 助手分别用「胸像 + 四角星」（员工侧、能力象征）与「戴耳麦的人头 + 话筒臂」（会员侧、在场服务）两套形状语言，均与普通会员的方框头像位拉开距离。完整对照见 `docs/icon-spec.md` 第 4 节。
- **无第三方图形**：48 个图形全部由矩形、圆、线段、折线、箭头、星形等基础几何自绘，不使用任何第三方商标、应用图标或聊天软件气泡轮廓。
- **主题自适应**：颜色只用 `currentColor`，深浅底由宿主文字色决定；次要细节用 35% 透明度分层，不依赖色板。
- **可访问性**：每个 SVG 带 `role="img"` 与 `aria-labelledby` 指向文件内 `<title>`，装饰性复用时由调用方加 `aria-hidden="true"`。

## 7. 已知限制与对接说明

- 仓库提供 `.fig` 源文件（`figma/2736-brand-icon-components.fig`，可用 Figma 桌面版 File → Open file 打开）以及插件源码、构建截图；未发布对外托管的 Figma 链接，按第 3 节步骤也可在任意 Figma 桌面版重建同一页面。
- Figma 内路径颜色为单色 `#131822`（Figma 无 `currentColor`）；代码侧以 SVG 的 `currentColor` 为准。
- 本组为纯静态图形资产，无后端接口、无数据库依赖；业务侧接入点只有两个：直接引用 `icons/` 下的 SVG，或在 Figma 中引用同名组件集。
- 预览页与截图用于目视核对，不参与自动化断言；自动化断言全部落在 `tests/` 两个脚本上。
