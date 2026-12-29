# mc-vanilla-plus

**简体中文** · [English](README.en.md)

用 Codex 从一句描述开始制作 Minecraft 原版增强风格的模型和像素贴图。也可以只重绘现有纹理，保留模型、UV、支点和动作。

**[下载完整技能包](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest) · [从零建模指南](references/from-zero.md) · [查阅 14 类参考](references/gallery.md) · [工具说明](references/tools.md)**

| 先看轮廓与厚度 | Aseprite · 青铜菱纹 | Blockbench · 赤铜火纹 |
|---|---|---|
| ![营灯素模](assets/samples/lantern/structure.png) | ![青铜菱纹营灯](assets/samples/lantern/aseprite/preview.png) | ![赤铜火纹营灯](assets/samples/lantern/blockbench/preview.png) |

这盏提梁营灯用了 13 个方块。提梁内孔、灯罩内退和顶盖厚度靠模型表现，铜扣、通风槽与灯纸纹样留给贴图。两版共用同一套几何和 UV。下载后打开 `references/lantern.html`，可以从八个角度同步比较，也能查看[五层 Aseprite 源稿](assets/samples/lantern/aseprite/trail_lamp.aseprite)和[四层 Blockbench 工程](assets/samples/lantern/blockbench/trail_lamp.bbmodel)。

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

## 在 Codex 里试一次

在新对话中输入 `$mc-vanilla-plus`，再说明物件、用途和想保留的部分。已有项目时，技能优先沿用同类资源的尺寸与风格。

**从零建模**

> $mc-vanilla-plus 做一只放在桌上的药箱，高度不超过一格。要有能看穿的提手，保留可编辑工程，给我正面、背面和打开后的预览。

**只重绘贴图**

> $mc-vanilla-plus 只重画这组木柜。保持模型和 UV，抽屉对齐，错开木纹和磨损。用同一机位对比改前与改后。

**只做评审**

> $mc-vanilla-plus 看这张 16×16 木板贴图和 3×3 平铺。找出太平、太碎或有复制感的地方，先别改文件。

需要绘制时，技能会先询问选用 Aseprite、Blockbench，还是两种都试。选 Blockbench 可以直接画。选择 Aseprite 联动时会分别检查编辑器和 MCP，自动下载由用户决定。实际可用功能取决于本机环境。

## 离线工具与示例

下载完整目录后，用浏览器打开下列 HTML 文件。

| 入口 | 用途 |
|---|---|
| `references/gallery.html` | 239 份图像文件、14 个题材、12 组精讲。可按关键词、题材、问题和动图筛选，放大或任选两图比较 |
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
