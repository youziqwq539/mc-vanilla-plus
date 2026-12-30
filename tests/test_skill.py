"""Run with python -B -m unittest discover -s tests, from the skill directory."""
import base64
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LANTERN = ROOT / "assets" / "samples" / "lantern"
sys.path.insert(0, str(ROOT / "scripts"))
import catalog
import check

try:
    from PIL import Image
except ImportError:
    Image = None


class Command(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def run_check(self, *args, success=True):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["check.py"] + list(map(str, args))):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                status = check.main()
        self.assertEqual(status, 0 if success else 1, out.getvalue()+err.getvalue())
        return out.getvalue() if success else err.getvalue()


class ModelTests(Command):
    def test_model_lock_allows_paint_but_catches_moved_uv(self):
        doc = {"name": "sample", "elements": [{"faces":{"n":{"uv":[1,2,3,4],"texture":0}}}],
               "textures": [{"id":"0","source":"old pixels","path":"first.png"}]}
        before, after = self.tmp / "old.bbmodel", self.tmp / "new.bbmodel"
        before.write_text(json.dumps(doc), encoding="utf-8")
        doc["textures"][0].update(path="second.png", source="changed")
        after.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("MODEL_OK", self.run_check("lock", before, after))
        doc["elements"][0]["faces"]["n"]["uv"][1] = 9
        after.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("uv[1]", self.run_check("lock", before, after, success=False))

    def test_model_lock_rejects_empty_model(self):
        f = self.tmp / "empty.bbmodel"
        f.write_text('{"elements":[],"textures":[]}', encoding="utf-8")
        self.assertIn("no Blockbench elements", self.run_check("lock", f, f, success=False))

    def test_layer_exception_is_explicit_and_still_catches_model_changes(self):
        a = LANTERN / "aseprite" / "trail_lamp.bbmodel"
        b = LANTERN / "blockbench" / "trail_lamp.bbmodel"
        self.assertIn(".layers", self.run_check("lock", a, b, success=False))
        args = ("lock", "--allow-paint-layers", a)
        self.assertIn("MODEL_OK 13", self.run_check(*args, b))
        changed = self.tmp / "changed.bbmodel"
        for key in ["uv", "texture", "width", "origin"]:
            doc = json.loads(b.read_text(encoding="utf-8"))
            elem = doc["elements"][0]
            if key == "uv":
                elem["faces"]["north"]["uv"][0] += 1
            elif key == "texture":
                elem["faces"]["north"]["texture"] = 1
            elif key == "width":
                doc["textures"][0]["width"] += 1
            else:
                elem["origin"][0] += 1
            changed.write_text(json.dumps(doc), encoding="utf-8")
            self.assertIn("." + key, self.run_check(*args, changed, success=False))

    def test_lantern_construction_and_export_match_at_32x(self):
        paths = [LANTERN / "structure.bbmodel"] + [
            LANTERN / name / "trail_lamp.bbmodel" for name in ["aseprite", "blockbench"]]
        drafts = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
        model = drafts[0]
        for variant in drafts[1:]:
            for key in ("elements", "groups", "outliner", "resolution"):
                self.assertEqual(model[key], variant[key])
        self.assertEqual(len(model["groups"]), 5)
        self.assertEqual(len(model["elements"]), 13)
        self.assertEqual(len(drafts[2]["textures"][0]["layers"]), 4)
        exported = json.loads((LANTERN / "trail_lamp.json").read_text(encoding="utf-8"))
        self.assertEqual(len(exported["elements"]), 13)
        self.assertEqual(exported["textures"]["0"], "study:block/trail_lamp")
        for cube, output in zip(model["elements"], exported["elements"]):
            for key in ("name", "from", "to"):
                self.assertEqual(cube[key], output[key])
            w, h, d = [2*(b-a) for a, b in zip(cube["from"], cube["to"])]
            self.assertTrue(min(w,h,d) > 0)
            self.assertEqual(len(cube["faces"]), 6)
            for side, face in cube["faces"].items():
                self.assertEqual(face["texture"], 0)
                self.assertEqual(output["faces"][side]["texture"], "#0")
                self.assertEqual(face["uv"], output["faces"][side]["uv"])
                u, v, r, b = face["uv"]
                self.assertTrue(0 <= u < r <= 16 and 0 <= v < b <= 16)
                expected = (w,h) if side in ("north","south") else (
                    (d,h) if side in ("east","west") else (w,d))
                self.assertEqual(((r-u)*8, (b-v)*4), expected)

    @unittest.skipIf(Image is None, "Pillow is optional")
    def test_lantern_textures_are_portable_and_cover_every_face(self):
        for name in ("aseprite", "blockbench"):
            folder = LANTERN / name
            doc = json.loads((folder / "trail_lamp.bbmodel").read_text(encoding="utf-8"))
            tex = doc["textures"][0]
            self.assertFalse(tex.get("path"))
            data = base64.b64decode(tex["source"].split(",", 1)[1], validate=True)
            with Image.open(io.BytesIO(data)) as embedded, Image.open(folder / "trail_lamp.png") as png:
                self.assertEqual(png.size, (128,64))
                self.assertEqual(embedded.size, png.size)
                self.assertEqual(embedded.convert("RGBA").tobytes(), png.convert("RGBA").tobytes())
                alpha = png.convert("RGBA").getchannel("A")
                for cube in doc["elements"]:
                    for face in cube["faces"].values():
                        box = [int(n * (8 if i%2 == 0 else 4)) for i,n in enumerate(face["uv"])]
                        self.assertEqual(alpha.crop(box).getextrema(), (255,255))


@unittest.skipIf(Image is None, "Pillow is optional")
class PNGTests(Command):
    def review(self, im, *args, success=True):
        p = self.tmp / "case.png"
        im.save(p)
        before = p.read_bytes()
        result = self.run_check("review", p, *args, success=success)
        self.assertEqual(before, p.read_bytes())
        return json.loads(result) if success else result

    def test_spot_uses_original_coordinates_and_inclusive_delta(self):
        im = Image.new("L", (12, 10), 80)
        im.putpixel((5, 6), 104)
        r = self.review(im, "--rect", 3, 4, 5, 5)
        self.assertEqual(r["spots"], [{"at": [5,6], "gap": 24}])
        self.assertEqual(self.review(im, "--delta", 25)["spot_count"], 0)

    def test_joined_light_and_alpha_edge_are_not_dust(self):
        im = Image.new("RGBA", (11, 5), (80, 80, 80, 255))
        for x in (1, 5, 6, 9):
            im.putpixel((x, 2), (250,250,250,255))
        im.putpixel((0, 1), (0,0,0,0))
        im.putpixel((9, 3), (0,0,0,110))
        r = self.review(im)
        self.assertEqual((r["solid_pixels"], r["spot_count"]), (53,0))

    def test_wrap_only_within_selected_tile(self):
        im = Image.new("L", (12, 8), 100)
        im.putpixel((3, 3), 190)
        im.putpixel((2, 3), 190)
        area = ("--rect", 3, 2, 5, 5)
        self.assertEqual(self.review(im, *area)["spot_count"], 0)
        self.assertEqual(self.review(im, *area, "--tile")["spot_count"], 1)
        im.putpixel((7, 3), 190)
        self.assertEqual(self.review(im, *area, "--tile")["spot_count"], 0)

    def test_repeat_can_be_off_grid_and_reports_absolute_pair(self):
        im = Image.new("L", (13, 8), 30)
        for x in (2, 9):
            im.putpixel((x, 4), 100)
        r = self.review(im, "--rect", 2, 4, 10, 3, "--patch", 3, 3)
        self.assertEqual(r["pairs"], [[[2,4], [9,4]]])
        im.putpixel((9, 4), 101)
        self.assertEqual(self.review(im, "--patch", 3, 3)["repeat_count"], 0)

    def test_vertical_pair_and_matching_transparency(self):
        im = Image.new("RGBA", (4, 8), (60,70,80,255))
        for y in (1, 5):
            im.putpixel((0, y), (62,72,78,255))
        self.assertEqual(self.review(im)["pairs"], [[[0,0], [0,4]]])
        for y in (0, 4):
            im.putpixel((3, y), (0,0,0,0))
        self.assertEqual(self.review(im)["pairs"], [])

    def test_no_flat_or_overlapping_only_matches(self):
        im = Image.new("L", (16, 4), 50)
        self.assertEqual(self.review(im)["repeat_count"], 0)
        for x in (0,2,4):
            im.putpixel((x,0), 90)
        self.assertEqual(self.review(im)["repeat_count"], 0)

    def test_all_transparent_and_invalid_inputs(self):
        im = Image.new("RGBA", (8,8))
        self.assertIn("transparent", self.review(im, success=False))
        for args in [("--delta", 0), ("--rect", 7, 7, 2, 1), ("--patch", 1, 2), ("--patch",9,9)]:
            with self.subTest(args=args):
                self.assertIn("CHECK_FAILED", self.review(im, *args, success=False))

    def test_example_reports_and_existing_region_commands(self):
        folder = ROOT / "assets" / "samples"
        bottles = folder / "bottles.png"
        wood = folder / "cabinet.png"
        self.run_check("region", wood, "--rect", 2,29,6,6, "--opaque")
        self.run_check("region", bottles, "--rect", 2,2,8,12, "--opaque")
        r = json.loads(self.run_check("region", bottles, "--rect", 2,44,8,6,
                                      "--tint-inset", 1, "--peak", 188))
        self.assertEqual(r["alpha"], {"clear":12,"solid":36})
        self.assertEqual(r["weighted_peak"], 188)
        r = json.loads(self.run_check("review", wood, "--rect", 2,29,26,6,
                                      "--patch", 3,3, "--delta", 12))
        self.assertIn([[7,30], [17,32]], r["pairs"])

    def test_reject_animated_input(self):
        p = self.tmp / "animated.png"
        im = Image.new("RGB", (4,4), "black")
        im.save(p, save_all=True, append_images=[Image.new("RGB", (4,4), "white")])
        self.assertIn("still frames", self.run_check("review", p, success=False))
        self.assertIn("still frames", self.run_check("keep", p, p, "--rect", 0,0,1,1, success=False))

    def test_keep_ignores_edits_outside_protected_regions(self):
        a, b = self.tmp / "桦木.png", self.tmp / "橡木.png"
        im = Image.new("RGB", (8, 8), (95, 100, 135))
        im.save(a)
        im.putpixel((3, 3), (210, 176, 113))
        im.convert("RGBA").save(b)
        args = ("keep", a, b, "--rect", 0, 0, 2, 2, "--rect", 4, 4, 4, 4)
        original = (a.read_bytes(), b.read_bytes())
        self.assertIn("KEEP_OK 2", self.run_check(*args))
        self.assertEqual(original, (a.read_bytes(), b.read_bytes()))
        self.assertIn("(3,3)", self.run_check(*args, "--rect", 2,2,2,2, success=False))

    def test_keep_checks_alpha_hidden_rgb_size_and_bounds(self):
        a, b = self.tmp / "a.png", self.tmp / "b.png"
        im = Image.new("RGBA", (5, 4), (64, 65, 66, 0))
        im.save(a)
        args = ("keep", a, b, "--rect", 1, 1, 4, 3)
        for change in [(64,65,66,1), (64,65,67,0)]:
            im.putpixel((4, 3), change)
            im.save(b)
            self.assertIn("(4,3)", self.run_check(*args, success=False))
        self.assertIn("inside", self.run_check("keep", a, b, "--rect", 1,1,5,3, success=False))
        Image.new("RGBA", (6, 4)).save(b)
        self.assertIn("size changed", self.run_check(*args, success=False))


class References(unittest.TestCase):
    def test_reference_search_can_open_a_real_matching_original(self):
        cards = catalog.read_cards()
        result = catalog.find_cards(cards, "木纹 钉位", group="家具陈设", issue="重复")
        bench = next(row for row in result if row["id"] == "F6")
        self.assertEqual(Path(bench["path"]), catalog.FOLDER / "f6-bench.png")
        self.assertTrue(Path(bench["path"]).is_file())
        self.assertEqual(catalog.find_cards(cards, "f6"), [bench])
        self.assertEqual(catalog.find_cards(cards, "F6", group="物品图标"), [])
        self.assertEqual(catalog.find_cards(cards, "F6", issue="碎"), [])
        self.assertEqual(catalog.find_cards(cards, "F6000"), [])
        with self.assertRaises(ValueError):
            catalog.find_cards(cards, "   ")
        with self.assertRaises(ValueError):
            catalog.find_cards(cards, "木", group="unknown")

    def test_exact_reference_lookup_respects_requested_copy(self):
        cards = catalog.read_cards()
        matches = catalog.find_cards(cards, "烛光冷餐拼盘")
        self.assertEqual(len(matches), 1)
        self.assertEqual({matches[0]["id"], *matches[0]["copies"]}, {"R128", "R129"})
        self.assertEqual(catalog.find_cards(cards, "r129")[0]["id"], "R129")
        self.assertEqual([r["id"] for r in catalog.find_cards(cards, "F1")], ["F1"])

    def test_cli_search_limits_results_without_writing(self):
        out = io.StringIO()
        gallery = ROOT / "references/gallery.html"
        before = gallery.stat().st_mtime_ns
        with patch.object(sys, "argv", ["catalog.py", "--find", "轮廓", "图标", "--limit", "1"]):
            with contextlib.redirect_stdout(out):
                self.assertEqual(catalog.main(), 0)
        self.assertEqual(before, gallery.stat().st_mtime_ns)
        result = json.loads(out.getvalue())
        self.assertGreater(result["matches"], 1)
        self.assertEqual(len(result["results"]), 1)
        self.assertTrue(Path(result["results"][0]["path"]).is_absolute())

    def test_model_comparison_views_and_links(self):
        page = ROOT / "references" / "lantern.html"
        for link in re.findall(r'(?:href|src)="([^"]+)"', page.read_text(encoding="utf-8")):
            dest = (page.parent / link).resolve()
            self.assertTrue(dest.is_file() and ROOT in dest.parents, link)
        for version in ("structure", "aseprite", "blockbench"):
            for view in ("front", "back", "left", "right", "top", "bottom", "reverse"):
                self.assertTrue((LANTERN / "views" / f"{version}-{view}.png").is_file())

    def test_comparisons_and_topic_coverage(self):
        cards = catalog.read_cards()
        ids = {c["id"]: c for c in cards}
        for code, card in ids.items():
            partner = ids[card["partner"]]
            self.assertNotEqual(code, partner["id"])
            self.assertNotIn(partner["id"], card["copies"])
            if card["featured"]:
                self.assertTrue(card["hint"])
                self.assertEqual((partner["partner"], partner["hint"]), (code, card["hint"]))
            else:
                self.assertEqual(card["group"], partner["group"])
            for duplicate in card["copies"]:
                self.assertIn(code, ids[duplicate]["copies"])
        for group in {c["group"] for c in cards}:
            tags = {t for c in cards if c["group"] == group for t in c["tags"]}
            self.assertEqual(tags, {"平", "碎", "重复"}, group)

    @unittest.skipIf(Image is None, "Pillow is optional")
    def test_reference_dimensions_and_frame_counts(self):
        for card in catalog.read_cards():
            with Image.open(catalog.FOLDER / card["file"]) as im:
                self.assertEqual(card["size"], f"{im.width}x{im.height}")
                self.assertEqual(card["frames"], getattr(im, "n_frames", 1))

    def test_offline_gallery_matches_sources(self):
        cards = catalog.read_cards()
        html = (ROOT / "references/gallery.html").read_text(encoding="utf-8")
        embedded = html.split(catalog.START)[1].split(catalog.END)[0]
        self.assertEqual(json.loads(embedded), cards)
        self.assertEqual({c["file"] for c in cards}, set(catalog.read_manifest()))
        self.assertEqual(len({c["original"] for c in cards}), len(cards))
        self.assertEqual(sum(c["featured"] for c in cards), 24)
        self.assertTrue(all(c["family"] and c["batch"] and c["title"] for c in cards))
        self.assertTrue(all(c["tags"] and c["look"] and c["avoid"] and c["use"] for c in cards))

    def test_original_folder_detects_replaced_and_unlisted_files(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            first = folder / "first.png"
            first.write_bytes(b"original")
            copy = folder / "copy.png"
            copy.write_bytes(first.read_bytes())
            records = {p.name: dict(original_name=p.name, sha256=catalog.digest(p)) for p in [first, copy]}
            with patch.object(catalog, "read_manifest", return_value=records):
                with contextlib.redirect_stdout(io.StringIO()):
                    catalog.check_source(folder)
                first.write_bytes(b"replacement")
                copy.rename(folder / "extra.png")
                with self.assertRaises(ValueError) as caught:
                    catalog.check_source(folder)
                self.assertEqual(json.loads(str(caught.exception)), {
                    "new": ["extra.png"], "absent": ["copy.png"], "changed": ["first.png"]})

    def test_relative_links(self):
        for doc in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith(("https://","http://")):
                    continue
                target = link.split("#",1)[0]
                if target:
                    path = (doc.parent / target).resolve()
                    self.assertTrue(ROOT in path.parents and path.is_file(), (doc,link))

    def test_repair_diagrams_match_text(self):
        notes = (ROOT / "references/review.md").read_text(encoding="utf-8")
        data = (ROOT / "references/swatches.js").read_text(encoding="utf-8")
        for page in ["palette.html", "gallery.html"]:
            html = (ROOT / "references" / page).read_text(encoding="utf-8")
            scripts = re.findall(r'<script[^>]+src="([^"]+)"', html)
            self.assertIn("swatches.js", scripts)
            for script in scripts:
                self.assertTrue((ROOT / "references" / script).is_file())
        rows = [re.findall("[234]{8}", s) for s in notes.splitlines() if s.startswith("33333333")]
        self.assertEqual(len(rows), 6)
        self.assertEqual(re.findall("'([234]{8})'", data), [s for col in zip(*rows) for s in col])


if __name__ == "__main__":
    unittest.main()
