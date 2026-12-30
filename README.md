# mc-vanilla-plus

**简体中文** · [English](README.en.md)

用 Codex 从一句描述开始制作 Minecraft 原版增强风格的模型和像素贴图。也可以只重绘现有纹理，保留模型、UV、支点和动作。

**[下载完整技能包](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest) · [从零建模指南](references/from-zero.md) · [查阅 14 类参考](references/gallery.md) · [工具说明](references/tools.md)**

## 裁缝摊 · 三版贴图实机对比

每件摆件的三版贴图都沿用同一套模型和 UV，图集均为 128 × 128 像素。**A** 是《千城百构》现用的 Blockbench MCP 版。**B** 和 **C** 都使用 `mc-vanilla-plus`，分别用 Aseprite MCP 和 Blockbench MCP 独立重绘。可以[对照软垫参考复看中列针插](references/study.md#裁缝摊复看)。

![裁缝摊游戏实拍。三列从左到右为双层木制线轴架、羊毛刺猬针插和双柱卷轴绣架，三行从上到下为 A、B、C 版贴图。](assets/showcase/market-tailor/compare.png)

## 提梁营灯 · 从素模到贴图

| 先看轮廓与厚度 | Aseprite · 青铜菱纹 | Blockbench · 赤铜火纹 |
|---|---|---|
| ![营灯素模](assets/samples/lantern/structure.png) | ![青铜菱纹营灯](assets/samples/lantern/aseprite/preview.png) | ![赤铜火纹营灯](assets/samples/lantern/blockbench/preview.png) |

这盏提梁营灯用了 13 个方块。提梁内孔、灯罩内退和顶盖厚度靠模型表现，铜扣、通风槽与灯纸纹样留给贴图。两版共用同一套几何和 UV。下载后打开 `references/lantern.html`，可以从八个角度同步比较，也能查看[五层 Aseprite 源稿](assets/samples/lantern/aseprite/trail_lamp.aseprite)和[四层 Blockbench 工程](assets/samples/lantern/blockbench/trail_lamp.bbmodel)。

## 参考图怎么用

看 [F6 木条长椅](references/collection/f6-bench.png)，三块靠背板的钉位整齐，木纹却在不同位置收住。把这个做法用到木柜上，可以保留抽屉间距和拉手位置，只改变木纹的长短。

1. **选图**　按造型、材质和风格打开 1–3 张参考，优先用你指定的图和项目成品。
2. **拆解**　看具体部位的色阶、色块大小、细节分布和结构厚度，分清贴图与场景光影。
3. **应用**　按目标网格或 UV 先试一个面，保留初稿，确认哪些地方应当不动。
4. **对照返修**　把参考和实际预览放在一起，找出偏差后回源稿修正，用同机位复查。交付时指出借鉴位置和实际变化。

下载后用浏览器打开 `references/gallery.html`，点「对照试稿」可并排查看参考、初稿和返修稿。点「看木面练习」体验 8 × 6 木面的修改过程。详见[四步示范](references/study.md)和[按词查图](references/tools.md#按词查图)。

## 安装

下载[发行版](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest)中以 `mc-vanilla-plus-` 开头的 ZIP，解压后把整个 `mc-vanilla-plus` 文件夹放入以下一个位置。保留子目录，让 `SKILL.md` 位于技能目录第一层。

| 使用范围 | 文件位置 |
|---|---|
| Windows 当前用户 | `%USERPROFILE%\.agents\skills\mc-vanilla-plus\SKILL.md` |
| macOS 或 Linux 当前用户 | `~/.agents/skills/mc-vanilla-plus/SKILL.md` |
| 只在一个项目使用 | `<项目目录>/.agents/skills/mc-vanilla-plus/SKILL.md` |

也可以在目标项目根目录用 Git 安装。

```sh
git clone https://github.com/youziqwq539/mc-vanilla-plus.git .agents/skills/mc-vanilla-plus
```

## 使用前需要装什么

技能包不含编辑器或 MCP 服务。按实际任务准备即可。

| 想做什么 | 需要准备 |
|---|---|
| 让 Codex 在 Blockbench 里建模、排 UV、画贴图或回贴预览 | [Blockbench 桌面版和 MCP 插件](#配置-blockbench-联动)，在 Codex 中配置插件的 HTTP 地址。 |
| 用 Aseprite 联动画贴图 | [Aseprite 1.3+](#安装-aseprite-源码自编译版) 和 [aseprite-mcp](#安装-aseprite-mcp)。下方示例需要 Node.js 22.6+。若还要在 Blockbench 实时建模或回贴，两边都要准备。 |
| 查图册、评审截图、离线检查模型和贴图 | 无需安装编辑器或 MCP。图册用浏览器打开，脚本依赖见[校验](#校验)。 |

### 配置 Blockbench 联动

使用 [jasonjgardner/blockbench-mcp-plugin](https://github.com/jasonjgardner/blockbench-mcp-plugin) 时，MCP 服务由 Blockbench 桌面插件直接提供。已有可用的联动可以沿用。

1. 打开 [Blockbench 桌面版](https://github.com/JannisX11/blockbench/releases)，在「文件 → 插件 → 从 URL 加载插件」中粘贴 [`https://jasonjgardner.github.io/blockbench-mcp-plugin/mcp.js`](https://jasonjgardner.github.io/blockbench-mcp-plugin/mcp.js)。启用插件并保持 Blockbench 运行。
2. 在「设置 → 常规」查看 `MCP Server Port` 和 `MCP Server Endpoint`。默认连接地址为 `http://localhost:3000/bb-mcp`。
3. 在 [Codex MCP 设置](https://developers.openai.com/codex/mcp/)中添加名为 `blockbench` 的 HTTP 服务，填写上一步的连接地址。使用 Codex CLI 时也可以运行以下命令。若已有同名配置，先核对现有设置，避免重复添加。

```sh
codex mcp add blockbench --url http://localhost:3000/bb-mcp
```

在 Codex 新对话里试一句「只调用 Blockbench MCP 的 [`get_capabilities`](https://jasonjgardner.github.io/blockbench-mcp-plugin/tools.html#tool-get_capabilities) 检查连接，不改工程」。能读到版本信息就表示连通，未打开工程也可以检查。若无法连接，见[排查步骤](references/tools.md#blockbench-联动前置)。

### 安装 Aseprite 源码自编译版

已有可用的 Aseprite 1.3 或更高版本，可以直接[安装 MCP](#安装-aseprite-mcp)。常说的「开源版」指用官方公开的源码自行编译的版本。Aseprite 的[许可协议](https://github.com/aseprite/aseprite/blob/main/EULA.txt)允许个人自用编译，限制向他人分发编译成品。想直接使用官方安装包可选[付费版](https://aseprite.org/buy/)。

1. **下载源码。** [直接下载 v1.3.18.7 完整源码 ZIP](https://github.com/aseprite/aseprite/releases/download/v1.3.18.7/Aseprite-v1.3.18.7-Source.zip)，或在[最新发行页](https://github.com/aseprite/aseprite/releases/latest)的 Assets 中选择 `Aseprite-v…-Source.zip`。跳过 GitHub 自动生成的 `Source code (zip)`，它缺少子模块。解压后打开源码根目录。
2. **准备编译工具。** 安装 [CMake](https://cmake.org/download/) 和 [Ninja](https://ninja-build.org/)，在终端用 `cmake --version` 和 `ninja --version` 检查。Windows 还需 [Git for Windows](https://gitforwindows.org/) 和 Visual Studio 2022 的「使用 C++ 的桌面开发」及 Windows SDK。macOS 需 Xcode，Linux 按[编译指南](https://github.com/aseprite/aseprite/blob/v1.3.18.7/INSTALL.md)安装对应发行版的依赖。其他版本以压缩包内的 `INSTALL.md` 为准。
3. **编译并启动一次。** Windows 双击 `build.cmd`，macOS 或 Linux 在源码根目录运行 `bash build.sh`。出现选项时选 `U`（User），按提示选择已有的 Skia 或下载匹配版本。编译完成后按终端输出的路径启动 Aseprite，保留程序旁的 `data` 目录。首次启动会创建扩展需要的配置目录。

### 安装 aseprite-mcp

这里以支持实时绘制和 `preflight` 检查的 [Aseprite AI Artist](https://github.com/with-pebbly/aseprite-ai-artist) 为例。它的 npm 包名是 `@pebbly/aseprite-ai-artist`。已有可用的联动时，直接检查连接，避免重复注册。

1. **准备环境。** 安装带 npm 和 npx 的 [Node.js](https://nodejs.org/en/download) 22.6 或更高版本。可用 `node --version` 和 `npx --version` 检查。下方命令会按需从 npm 获取工具，也可以[直接下载 MCP 包 v0.9.1](https://registry.npmjs.org/@pebbly/aseprite-ai-artist/-/aseprite-ai-artist-0.9.1.tgz)。
2. **安装编辑器扩展。** 先保存工作并退出 Aseprite。在终端运行以下命令，完成后重新打开 Aseprite，留着窗口。

```sh
npx "@pebbly/aseprite-ai-artist" install-extension
```

3. **连接 Codex。** 先预览将写入的配置。

```sh
npx "@pebbly/aseprite-ai-artist" install codex --dry-run
```

核对后运行以下命令，把 MCP 服务注册到用户的 `~/.codex/config.toml`。

```sh
npx "@pebbly/aseprite-ai-artist" install codex
```

4. **验证连接。** 重启 Codex，在 Aseprite 里打开一张测试图，然后运行诊断。

```sh
npx "@pebbly/aseprite-ai-artist" doctor
```

在 Codex 新对话里输入「只调用 Aseprite 的 `preflight` 检查当前连接，不切换模式，不修改图片」。实时模式返回 `ready: true` 即可开始。工具没出现时检查 Codex 的 MCP 配置，扩展没连上时检查 Aseprite 是否已重启并启用扩展。便携版或自定义目录可查[上游安装与排错指南](https://github.com/with-pebbly/aseprite-ai-artist/blob/main/docs/INSTALL.md)。

## 在 Codex 里试一次

在新对话中输入 `$mc-vanilla-plus`，再说明物件、用途和想保留的部分。已有项目时，技能优先沿用同类资源的尺寸与风格。

**从零建模**

> $mc-vanilla-plus 做一只放在桌上的药箱，高度不超过一格。要有能看穿的提手，保留可编辑工程，给我正面、背面和打开后的预览。

**只重绘贴图**

> $mc-vanilla-plus 只重画这组木柜。保持模型和 UV，抽屉对齐，错开木纹和磨损。用同一机位对比改前与改后。

**只做评审**

> $mc-vanilla-plus 看这张 16×16 木板贴图和 3×3 平铺。找出太平、太碎或有复制感的地方，先别改文件。

需要绘制时，技能会先询问选用 Aseprite、Blockbench，还是两种都试。缺少前置时会列出缺项，询问是否自动下载。你也可以选择手动安装或先做离线工作。只有你明确授权后，才会下载、安装或修改配置。

## 离线工具与示例

下载完整目录后，用浏览器打开下列 HTML 文件。

| 入口 | 用途 |
|---|---|
| `references/gallery.html` | 239 份图像文件、14 个题材、12 组精讲。可筛选、放大、任选两张参考比较，或载入本地初稿和返修稿，对照原图查看 |
| `references/palette.html` | 15 组色板、108 个色值、木纹试片、深浅底预览与 3×3 平铺 |
| `references/lantern.html` | 同一盏营灯的素模、两套贴图和八个视角 |

新物件通常从[造型与贴图分工](references/modeling.md)开始。做材质变体可读[材质画法](references/materials.md)，需要调整层次和疏密时参考[返修示例](references/review.md)。

## 校验

在仓库根目录运行。图册校验只需 Python 标准库。完整的像素检查和测试还需要 Pillow。

```sh
python -B scripts/catalog.py
python -B -m unittest discover -s tests -v
```

更多命令见[工具说明](references/tools.md)，包括比较模型和 UV、检查换材时不能改动的区域，以及定位孤立亮点和重复图块。

## 授权范围

技能代码、文档和原创样稿采用 [MIT 许可证](LICENSE)。

**收藏图单独授权。** `references/collection/` 中的 239 份图片随项目公开展示和分发，原作者保留各自作品的权利。仓库的 MIT 许可证不适用于这些图片。请先阅读[收藏图说明](references/collection/NOTICE.md)和[来源清单](references/collection/SOURCES.tsv)。[草药摊实机对照](references/approved.png)用于展示绘制效果。
