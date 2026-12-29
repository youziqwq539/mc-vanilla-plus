# mc-vanilla-plus

[简体中文](README.md) · **English**

Use Codex to turn a short description into a Minecraft model with vanilla-style pixel art. You can also repaint an existing asset while keeping its geometry, UVs, pivots, and animations intact.

**[Download the full skill](https://github.com/youziqwq539/mc-vanilla-plus/releases/latest) · [Model from scratch](references/from-zero.md) · [Browse 14 reference categories](references/gallery.md) · [Tool guide](references/tools.md)**

The skill instructions, in-depth guides, and offline gallery are in Simplified Chinese. You can use the English prompts below in Codex.

| Shape and thickness | Aseprite · Bronze with diamonds | Blockbench · Copper with flames |
|---|---|---|
| ![Untextured camp lantern showing the open handle and recessed panels](assets/samples/lantern/structure.png) | ![Bronze camp lantern with a diamond pattern](assets/samples/lantern/aseprite/preview.png) | ![Copper camp lantern with a flame pattern](assets/samples/lantern/blockbench/preview.png) |

This camp lantern uses 13 cuboids. The model gives the handle its opening, sets the shade back into the frame, and gives the lid thickness. The textures add copper fasteners, vents, and patterns on the paper shade. Both versions share the same geometry and UVs.

After downloading the skill, open `references/lantern.html` to compare the two finishes side by side from eight angles. You can also inspect the [five-layer Aseprite file](assets/samples/lantern/aseprite/trail_lamp.aseprite) and the [four-layer Blockbench project](assets/samples/lantern/blockbench/trail_lamp.bbmodel).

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

## Try it in Codex

Start a new chat with `$mc-vanilla-plus`. Describe the object, how you plan to use it, and what should stay unchanged. In an existing project, the skill follows the scale and style of similar assets.

**Build a model from scratch**

> $mc-vanilla-plus Make a tabletop medicine chest no more than one block tall. Give it a handle I can see through. Keep the editable project and show me the front, the back, and a view with the lid open.

**Repaint textures only**

> $mc-vanilla-plus Repaint these wooden cabinets. Keep the geometry and UVs unchanged. Leave the drawers aligned, but vary the wood grain and wear across them. Show before and after views from the same camera angle.

**Review without editing**

> $mc-vanilla-plus Review this 16×16 plank texture and its 3×3 tiled preview. Point out areas that look flat, noisy, or repetitive. Leave the files unchanged.

Before painting, the skill asks whether you want to use Aseprite, Blockbench, or both. You can paint directly in Blockbench. If you choose Aseprite, the skill checks for the editor and the Aseprite MCP server separately. You decide whether to download any missing tools. Available features depend on your local setup.

## Offline tools and examples

Once you have the full folder, open these files in a browser.

| File | What you can do |
|---|---|
| `references/gallery.html` | Browse 239 image files across 14 categories and 12 guided comparisons. Filter by keyword, subject, visual issue, or animation. Zoom in or compare any two images. |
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
