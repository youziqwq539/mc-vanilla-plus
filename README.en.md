# mc-vanilla-plus

[简体中文](README.md) · **English**

Use Codex to turn a short description into a Minecraft model with vanilla-style pixel art. You can also repaint an existing asset while keeping its geometry, UVs, pivots, and animations intact.

**[Download the full skill](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest) · [Model from scratch](references/from-zero.md) · [Browse 14 reference categories](references/gallery.md) · [Tool guide](references/tools.md)**

The skill instructions, in-depth guides, and offline gallery are in Simplified Chinese. You can use the English prompts below in Codex.

## Tailor’s stall · In-game texture comparison

Each prop uses the same model, UVs, and 128 × 128 atlas size across all three versions. **A** shows the Blockbench MCP textures currently used in *A Thousand Towns*. **B** and **C** show independent repaints made with `mc-vanilla-plus` using Aseprite MCP and Blockbench MCP, respectively. The [pincushion review](references/study.md#裁缝摊复看) uses a fabric reference to compare the middle column.

![In-game views of the Two-Tier Wooden Thread Carousel, Wool Hedgehog Pincushion, and Walnut Embroidery Scroll Frame from left to right. Rows A, B, and C run from top to bottom.](assets/showcase/market-tailor/compare.en.png)

## Camp lantern · From model to texture

| Shape and thickness | Aseprite · Bronze with diamonds | Blockbench · Copper with flames |
|---|---|---|
| ![Untextured camp lantern showing the open handle and recessed panels](assets/samples/lantern/structure.png) | ![Bronze camp lantern with a diamond pattern](assets/samples/lantern/aseprite/preview.png) | ![Copper camp lantern with a flame pattern](assets/samples/lantern/blockbench/preview.png) |

This camp lantern uses 13 cuboids. The model gives the handle its opening, sets the shade back into the frame, and gives the lid thickness. The textures add copper fasteners, vents, and patterns on the paper shade. Both versions share the same geometry and UVs.

After downloading the skill, open `references/lantern.html` to compare the two finishes side by side from eight angles. You can also inspect the [five-layer Aseprite file](assets/samples/lantern/aseprite/trail_lamp.aseprite) and the [four-layer Blockbench project](assets/samples/lantern/blockbench/trail_lamp.bbmodel).

## How the skill uses references

On the [F6 bench](references/collection/f6-bench.png), the fasteners line up on all three back slats, but the streaks of grain end at different points. On a cabinet, the same idea keeps the drawers and handles aligned while varying the length of the grain.

1. **Select references.** Open one to three relevant images for shape, material, and style. Your references and existing project assets take priority.
2. **Study a detail.** Look at shading, cluster size, detail placement, and thickness. Separate painted details from scene lighting.
3. **Apply it.** Try one face on the target pixel grid or UV layout. Keep the first draft and identify what should stay fixed.
4. **Compare and revise.** Check the preview against the reference, correct visible problems in the editable source, then export and check again from the same angle. The handoff identifies the reference detail and the visible result.

After downloading, open `references/gallery.html` and select **对照试稿** to compare a reference with your local draft and revision. Choose **看木面练习** for an 8 × 6 wood sample. The [worked examples](references/study.md) and [reference search guide](references/tools.md#按词查图) are in Simplified Chinese.

## Installation

Download the ZIP whose name starts with `mc-vanilla-plus-` from the [latest release](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest). Extract it and move the entire `mc-vanilla-plus` folder to one of the locations below. Keep all subfolders intact and check that `SKILL.md` sits directly inside `mc-vanilla-plus`.

| Scope | Location of the installed skill |
|---|---|
| Current user on Windows | `%USERPROFILE%\.agents\skills\mc-vanilla-plus\SKILL.md` |
| Current user on macOS or Linux | `~/.agents/skills/mc-vanilla-plus/SKILL.md` |
| One project only | `<project-root>/.agents/skills/mc-vanilla-plus/SKILL.md` |

To install with Git for a single project, run this command from the project root.

```sh
git clone https://github.com/youziqwq539/mc-vanilla-plus.git .agents/skills/mc-vanilla-plus
```

## Prerequisites

The skill package does not include editors or MCP servers. Install only what you need for your workflow.

| Task | What you need |
|---|---|
| Let Codex model, edit UVs, paint, or preview textures in Blockbench | **Blockbench desktop, a bridge plugin, and a Blockbench MCP server configured in Codex.** The example below also needs Node.js and npm. |
| Paint through the Aseprite integration | [Aseprite 1.3+](#build-aseprite-from-source) and [aseprite-mcp](#install-aseprite-mcp). The example below requires Node.js 22.6+. Set up both integrations if Codex will also model or preview textures in Blockbench. |
| Browse the gallery, review screenshots, or check model and texture files offline | No editor or MCP server required. Open the gallery in a browser. See [Validation](#validation) for script dependencies. |

### Connect Blockbench to Codex

This example uses [sosadly/blockbench-mcp](https://github.com/sosadly/blockbench-mcp#installation). If you already have a working integration, keep it.

1. Install [Blockbench desktop](https://github.com/JannisX11/blockbench/releases) version 4.8 or later and [Node.js](https://nodejs.org/en/download) version 18 or later with npm. We recommend the current LTS release of Node.js. The web editor cannot run this bridge.
2. Download and extract the MCP project's source code. In the directory containing `package.json`, run `npm install` followed by `npm run build`. In Blockbench, choose **File → Plugins → Load Plugin from File** and select `plugin/blockbench_mcp.js` from that directory. On first load, review the network permission the bridge requests for its local connection. Confirm the service has started and leave Blockbench open.
3. In [Codex MCP settings](https://developers.openai.com/codex/mcp/), add a local stdio server named `blockbench`. Set the command to `node` and pass the absolute path to the built `dist/index.js` as its argument. If you use the Codex CLI, you can register the server by running the following command once with your actual path.

```sh
codex mcp add blockbench -- node "/absolute/path/to/blockbench-mcp/dist/index.js"
```

In a new Codex chat, try “Check the Blockbench MCP connection using only `get_status`. Leave the project unchanged.” If you see the editor state, the connection works. If the tool is missing, check the Codex configuration. If the tool runs but cannot connect, check that Blockbench is open, the plugin is running, and both sides use the same port (default `8787`). See the [troubleshooting guide](references/tools.md#blockbench-联动前置).

### Build Aseprite from source

If you already have Aseprite 1.3 or later, skip to [MCP setup](#install-aseprite-mcp). Aseprite publishes its source code under a [license](https://github.com/aseprite/aseprite/blob/main/EULA.txt) that permits personal builds and restricts redistribution. You can also [buy the official prebuilt version](https://aseprite.org/buy/).

1. **Download the source.** Get the [complete v1.3.18.7 source ZIP](https://github.com/aseprite/aseprite/releases/download/v1.3.18.7/Aseprite-v1.3.18.7-Source.zip) or choose `Aseprite-v…-Source.zip` under **Assets** on the [latest release page](https://github.com/aseprite/aseprite/releases/latest). Skip GitHub's automatic `Source code (zip)` archive, which omits submodules. Extract the archive and open the source directory.
2. **Install the build tools.** Install [CMake](https://cmake.org/download/) and [Ninja](https://ninja-build.org/). Check both with `cmake --version` and `ninja --version`. On Windows, also install [Git for Windows](https://gitforwindows.org/) and the Visual Studio 2022 **Desktop development with C++** workload with the Windows SDK. On macOS, install Xcode. On Linux, use the dependency list for your distribution in the [build guide](https://github.com/aseprite/aseprite/blob/v1.3.18.7/INSTALL.md). For other versions, follow the archive's `INSTALL.md`.
3. **Build and launch once.** On Windows, double-click `build.cmd`. On macOS or Linux, run `bash build.sh` from the source directory. Choose `U` (User) when prompted and select an existing Skia build or let the script download a matching one. Launch Aseprite from the path printed at the end of the build. Keep the adjacent `data` folder in place. The first launch creates the configuration directory the extension needs.

### Install aseprite-mcp

This example uses [Aseprite AI Artist](https://github.com/with-pebbly/aseprite-ai-artist) for live painting and the `preflight` connection check. Its npm package is `@pebbly/aseprite-ai-artist`. If you already have a working integration, skip to the connection check to avoid registering the same server twice.

1. **Check the runtime.** Install [Node.js](https://nodejs.org/en/download) 22.6 or later with npm and npx. Check with `node --version` and `npx --version`. The commands below fetch the package from npm as needed. A [direct download of MCP package v0.9.1](https://registry.npmjs.org/@pebbly/aseprite-ai-artist/-/aseprite-ai-artist-0.9.1.tgz) is also available.
2. **Install the editor extension.** Save your work and quit Aseprite. Run the following command in a terminal, then reopen Aseprite and leave it running.

```sh
npx "@pebbly/aseprite-ai-artist" install-extension
```

3. **Connect Codex.** Preview the proposed configuration first.

```sh
npx "@pebbly/aseprite-ai-artist" install codex --dry-run
```

After reviewing the changes, run the following command to register the MCP server in your user-level `~/.codex/config.toml`.

```sh
npx "@pebbly/aseprite-ai-artist" install codex
```

4. **Check the connection.** Restart Codex, open a test image in Aseprite, and run the diagnostic command.

```sh
npx "@pebbly/aseprite-ai-artist" doctor
```

In a new Codex chat, try “Call only Aseprite's `preflight` to check the connection. Keep the current mode and leave the image unchanged.” A live session reporting `ready: true` is ready to paint. If the tool is missing, check the MCP configuration in Codex. If the extension is disconnected, check that you have restarted Aseprite and enabled the extension. See the [upstream setup and troubleshooting guide](https://github.com/with-pebbly/aseprite-ai-artist/blob/main/docs/INSTALL.md) for portable installations and custom paths.

## Try it in Codex

Start a new chat with `$mc-vanilla-plus`. Describe the object, how you plan to use it, and what should stay unchanged. In an existing project, the skill follows the scale and style of similar assets.

**Build a model from scratch**

> $mc-vanilla-plus Make a tabletop medicine chest no more than one block tall. Give it a handle I can see through. Keep the editable project and show me the front, the back, and a view with the lid open.

**Repaint textures only**

> $mc-vanilla-plus Repaint these wooden cabinets. Keep the geometry and UVs unchanged. Leave the drawers aligned, but vary the wood grain and wear across them. Show before and after views from the same camera angle.

**Review without editing**

> $mc-vanilla-plus Review this 16×16 plank texture and its 3×3 tiled preview. Point out areas that look flat, noisy, or repetitive. Leave the files unchanged.

Before painting, the skill asks whether you want to use Aseprite, Blockbench, or both. If a component is missing, the skill identifies it and asks whether to download it. You can also choose manual setup or continue with offline work. Downloads, installation, and configuration changes each require your permission.

## Offline tools and examples

Once you have the full folder, open these files in a browser.

| File | What you can do |
|---|---|
| `references/gallery.html` | Browse 239 image files across 14 categories and 12 guided comparisons. Filter and enlarge images, compare two references, or load a local draft and revision alongside a reference. |
| `references/palette.html` | Explore 15 palettes with 108 colors, inspect wood grain samples, and preview textures on light and dark backgrounds or in a 3×3 grid. |
| `references/lantern.html` | Compare the untextured lantern and both painted versions from eight angles. |

For a new asset, start with [what to model and what to paint](references/modeling.md). Use the [material guide](references/materials.md) for variants and the [revision examples](references/review.md) to refine shading and decide where to concentrate detail.

## Validation

Run these commands from the repository root. The gallery check uses only the Python standard library. The full pixel checks and test suite also require Pillow.

```sh
python -B scripts/catalog.py
python -B -m unittest discover -s tests -v
```

The [tool guide](references/tools.md) includes commands for comparing geometry and UVs, protecting parts of a texture during material swaps, and finding isolated highlights and repeated patches.

## Licensing

The [MIT License](LICENSE) covers the skill's code, documentation, and original examples.

**The reference collection has separate terms.** The project includes 239 image files in `references/collection/` with permission to display and distribute them as part of this project. The original rights holders retain their rights. The MIT License does not cover these images. Check the [collection notice](references/collection/NOTICE.md) and [source list](references/collection/SOURCES.tsv) before reusing them. The [in-game herbalist stall comparison](references/approved.png) illustrates the painting techniques.
