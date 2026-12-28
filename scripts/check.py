"""Read-only checks for Blockbench texture revisions and individual PNG swatches."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


def model(path, allow_paint_layers=False):
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(doc, dict) or not isinstance(doc.get("elements"), list) or not doc["elements"]:
        raise ValueError(f"{path} has no Blockbench elements")
    if not isinstance(doc.get("textures"), list) or not doc["textures"]:
        raise ValueError(f"{path} has no Blockbench texture list")
    # Compare the serialized structure strictly. File names and texture pixels
    # can change. Texture order, IDs, dimensions and all face data must match.
    doc.pop("name", None)
    for item in doc["textures"]:
        if not isinstance(item, dict):
            raise ValueError(f"{path} has an unsupported texture entry")
        for key in ("source", "path", "relative_path", "name"):
            item.pop(key, None)
        if allow_paint_layers:
            item.pop("layers", None)
            item.pop("layers_enabled", None)
    return doc


def difference(a, b, key="$"):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a.keys() | b.keys()):
            if k not in a or k not in b:
                return key + "." + k
            bad = difference(a[k], b[k], key + "." + k)
            if bad:
                return bad
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return key + ".length"
        for i, (x, y) in enumerate(zip(a, b)):
            bad = difference(x, y, f"{key}[{i}]")
            if bad:
                return bad
    elif a != b:
        return key
    return None


def lock(args):
    old = model(args.before, args.allow_paint_layers)
    new = model(args.after, args.allow_paint_layers)
    bad = difference(old, new)
    if bad:
        raise ValueError("First structural difference at " + bad)
    print("MODEL_OK", len(new["elements"]), "elements,", len(new["textures"]), "textures")


def open_png(path):
    try:
        from PIL import Image
    except ImportError:
        raise ValueError("PNG checks require Pillow. Manual inspection is described in references/tools.md.") from None
    atlas = Image.open(path, formats=["PNG"])
    if atlas.is_animated:
        atlas.close()
        raise ValueError("Check still frames individually")
    return atlas


def validate_rect(atlas, rect):
    x, y, w, h = rect
    if min(x, y) < 0 or min(w, h) <= 0 or x+w > atlas.width or y+h > atlas.height:
        raise ValueError("Region must be inside the atlas")
    return x, y, x+w, y+h


def read_patch(args, max_pixels=None):
    with open_png(args.png) as atlas:
        x, y, w, h = args.rect or (0, 0, atlas.width, atlas.height)
        box = validate_rect(atlas, (x, y, w, h))
        if max_pixels is not None and w*h > max_pixels:
            raise ValueError(f"Select one face or tile with --rect (at most {max_pixels} pixels)")
        patch = atlas.crop(box).convert("RGBA")
    return patch, (x, y, w, h)


def keep(args):
    """Check only UV regions that must stay identical across material variants."""
    with open_png(args.before) as old, open_png(args.after) as new:
        if old.size != new.size:
            raise ValueError(f"Atlas size changed: {old.size} -> {new.size}")
        for rect in args.rect:
            box = validate_rect(old, rect)
            a = old.crop(box).convert("RGBA")
            b = new.crop(box).convert("RGBA")
            # Compare all channels, including RGB beneath transparent texels.
            if a.tobytes() == b.tobytes():
                continue
            for j in range(a.height):
                for i in range(a.width):
                    p, q = a.getpixel((i, j)), b.getpixel((i, j))
                    if p != q:
                        raise ValueError(f"Changed RGBA at ({box[0]+i},{box[1]+j}): {p} -> {q}")
    print("KEEP_OK", len(args.rect), "unchanged regions")


def region(args):
    patch, (x, y, w, h) = read_patch(args)
    n = args.tint_inset
    if n is not None and (n < 0 or 2*n >= w):
        raise ValueError("The inset must leave at least one centre column")
    colors = Counter()
    alpha = Counter()
    peak = 0
    for j in range(h):
        for i in range(w):
            r, g, b, a = patch.getpixel((i, j))
            where = f"({x+i},{y+j})"
            if args.opaque and a != 255:
                raise ValueError("Unexpected transparency at " + where)
            if n is not None:
                border = i < n or i >= w-n
                if a != (0 if border else 255):
                    raise ValueError("Tint mask opacity at " + where)
                if not border and not (0 < r == g == b):
                    raise ValueError("Expected a non-black neutral tint at " + where)
            alpha["clear" if a == 0 else "solid" if a == 255 else "partial"] += 1
            if a:
                colors[f"#{r:02x}{g:02x}{b:02x}"] += 1
                peak = max(peak, 3*r + 6*g + b)
    if not colors:
        raise ValueError("All pixels in this region are transparent")
    print(json.dumps(dict(area=[x,y,w,h], rgb_count=len(colors), alpha=dict(alpha),
                          top=colors.most_common(4), weighted_peak=peak/10)))
    if args.peak is not None and peak > 10*args.peak:
        raise ValueError("Above the selected brightness limit")


def bright_spots(patch, x, y, delta, tile):
    """Only test solid centres surrounded by eight solid pixels on this face."""
    w, h = patch.size
    if min(w, h) < 3:
        return []
    edge = 0 if tile else 1
    values = []
    for j in range(h):
        row = []
        for i in range(w):
            r, g, b, a = patch.getpixel((i, j))
            row.append(3*r + 6*g + b if a == 255 else None)
        values.append(row)
    spots = []
    for j in range(edge, h-edge):
        for i in range(edge, w-edge):
            centre = values[j][i]
            if centre is None:
                continue
            ring = [values[(j+dy) % h][(i+dx) % w]
                    for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
            if None in ring:
                continue
            gap = centre - max(ring)
            if gap >= 10*delta:
                spots.append(dict(at=[x+i, y+j], gap=gap/10))
    return sorted(spots, key=lambda item: -item["gap"])


def repeated_windows(patch, x, y, pw, ph):
    """Find exact, non-overlapping opaque repeats, even off a regular grid."""
    w, h = patch.size
    nx, ny = w-pw+1, h-ph+1
    if min(nx, ny) <= 0 or (2*pw > w and 2*ph > h):
        return []
    # Bound the maximum number of bytes used by distinct window keys.
    if nx*ny*pw*ph*4 > 64*1024*1024:
        raise ValueError("Too many large windows. Use a smaller --rect or --patch")
    hits = defaultdict(list)
    for j in range(ny):
        for i in range(nx):
            block = patch.crop((i, j, i+pw, j+ph))
            if block.getextrema()[3][0] < 255 or block.getcolors(1) is not None:
                continue
            hits[block.tobytes()].append((x+i, y+j))
    pairs = []
    for places in hits.values():
        if len(places) < 2:
            continue
        # Scan order already gives us the top and bottom extremes. Two equal
        # rectangles are disjoint iff either axis separates them completely.
        if places[-1][1] - places[0][1] >= ph:
            a, b = places[0], places[-1]
        else:
            a, b = min(places), max(places)
            if b[0] - a[0] < pw:
                continue
        pairs.append([a, b])
    return pairs


def review(args):
    if not 1 <= args.delta <= 255:
        raise ValueError("--delta must be between 1 and 255")
    patch, area = read_patch(args, max_pixels=262144)
    x, y, w, h = area
    pw, ph = args.patch or (4, 4)
    if args.patch and (not 2 <= pw <= w or not 2 <= ph <= h):
        raise ValueError("--patch must be at least 2 by 2 and fit the selected area")
    if patch.getextrema()[3][1] == 0:
        raise ValueError("All pixels in this region are transparent")
    spots = bright_spots(patch, x, y, args.delta, args.tile)
    repeats = repeated_windows(patch, x, y, pw, ph)
    # These observations are not pass/fail criteria. A screw or trim can be deliberate.
    print(json.dumps(dict(area=area, solid_pixels=patch.getchannel("A").histogram()[255],
                          delta=args.delta, tile=args.tile, patch=[pw, ph],
                          spot_count=len(spots), spots=spots[:8],
                          repeat_count=len(repeats), pairs=repeats[:8])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    compare = commands.add_parser("lock", help="Compare two textured .bbmodel files")
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    compare.add_argument("--allow-paint-layers", action="store_true",
                         help="Allow different paint layers inside texture slots. Still check UV and geometry.")
    compare.set_defaults(run=lock)
    fixed = commands.add_parser("keep", help="Compare unchanged RGBA areas of two aligned static PNGs")
    fixed.add_argument("before", type=Path)
    fixed.add_argument("after", type=Path)
    fixed.add_argument("--rect", action="append", required=True, type=int, nargs=4,
                       metavar=("X", "Y", "W", "H"), help="Region to keep (repeat for multiple regions)")
    fixed.set_defaults(run=keep)
    scan = commands.add_parser("region", help="Inspect one static PNG region (requires Pillow)")
    scan.add_argument("png", type=Path)
    scan.add_argument("--rect", nargs=4, type=int, metavar=("X", "Y", "W", "H"))
    mode = scan.add_mutually_exclusive_group()
    mode.add_argument("--opaque", action="store_true")
    mode.add_argument("--tint-inset", type=int, metavar="N")
    scan.add_argument("--peak", type=int, metavar="LIMIT")
    scan.set_defaults(run=region)
    visual = commands.add_parser("review", help="Report visual clues without grading or changing a PNG")
    visual.add_argument("png", type=Path)
    visual.add_argument("--rect", nargs=4, type=int, metavar=("X", "Y", "W", "H"))
    visual.add_argument("--delta", type=int, default=24, help="Minimum gap above all 8 neighbours (default 24)")
    visual.add_argument("--tile", action="store_true", help="Wrap bright-spot neighbours within one seamless tile")
    visual.add_argument("--patch", type=int, nargs=2, metavar=("W", "H"), help="Exact repeat window (default 4 4)")
    visual.set_defaults(run=review)
    args = parser.parse_args()
    if getattr(args, "peak", None) is not None and not 0 <= args.peak <= 255:
        parser.error("--peak must be between 0 and 255")
    try:
        args.run(args)
    except (OSError, ValueError) as err:
        print("CHECK_FAILED", err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
