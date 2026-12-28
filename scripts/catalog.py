"""Validate the bundled examples. --sync refreshes the offline browser."""
import argparse
import csv
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent / "references"
FOLDER = ROOT / "collection"
START = '<script id="catalog" type="application/json">'
END = "</script>"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".jfif", ".gif", ".webp"}
TOPIC = re.compile(r"\| \[([^\]]+)\]\(topics/([a-z-]+\.md)\) \| [^|]+ \| (\d+) \|")
ROW = re.compile(r"\[([A-Z]\d+) ([^\]]+)\]\(\.\./collection/([a-z0-9-]+\.(?:webp|png|jpe?g|jfif|gif))\)")
PAIR = re.compile(r"\| ([A-Z]\d+) ↔ ([A-Z]\d+) \| ([^|]+) \|")


def digest(path):
    with path.open("rb") as stream:
        checksum = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def read_manifest():
    with (FOLDER / "SOURCES.tsv").open(encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f, delimiter="\t"))
    sources = {r["file"]: r for r in records}
    originals = {r["original_name"] for r in records}
    if not sources or len(records) != len(sources) or len(records) != len(originals):
        raise ValueError("Missing or duplicate file name in SOURCES.tsv")
    images = {p.name for p in FOLDER.iterdir() if p.suffix.lower() in EXTENSIONS}
    if images != set(sources):
        raise ValueError("Image list mismatch: " + ", ".join(sorted(images ^ set(sources))))
    return sources


def check_source(source):
    """Match original names and bytes, preserving distinct copies of the same image."""
    if not source.is_dir():
        raise ValueError(f"Missing source folder: {source}")
    expected = {r["original_name"]: r["sha256"] for r in read_manifest().values()}
    found = {f.relative_to(source).as_posix(): digest(f) for f in source.rglob("*")
             if f.is_file() and f.suffix.lower() in EXTENSIONS}
    changes = {"new": found.keys() - expected.keys(),
               "absent": expected.keys() - found.keys(),
               "changed": {n for n in found.keys() & expected.keys() if found[n] != expected[n]}}
    if any(changes.values()):
        raise ValueError(json.dumps({k: sorted(v) for k, v in changes.items()}, ensure_ascii=False))
    print("SOURCE_OK", len(found), "files,", len(set(found.values())), "unique")


def read_index():
    topics, pairs = [], {}
    for line in (ROOT / "gallery.md").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("| ["):
            topic = TOPIC.fullmatch(line)
            if not topic:
                raise ValueError("Malformed topic: " + line)
            topics.append(topic.groups())
        elif line.startswith("| ") and "↔" in line:
            pair = PAIR.fullmatch(line)
            if not pair:
                raise ValueError("Malformed comparison: " + line)
            a, b, hint = pair.groups()
            if a == b or a in pairs or b in pairs or not hint.strip():
                raise ValueError("Invalid comparison: " + line)
            pairs[a] = (b, hint)
            pairs[b] = (a, hint)
    pages = {f.name for f in (ROOT / "topics").glob("*.md")}
    if {name for _, name, _ in topics} != pages or len(pages) != len(topics):
        raise ValueError("Check topic links in gallery.md")
    return topics, pairs


def read_cards():
    sources = read_manifest()
    topics, pairs = read_index()
    cards, ids = [], set()
    families, copies = defaultdict(list), defaultdict(list)
    for group, page, count in topics:
        start = len(cards)
        family = caution = ""
        doc = (ROOT / "topics" / page).read_text(encoding="utf-8-sig")
        if doc.splitlines()[:1] != ["# " + group]:
            raise ValueError("Topic heading mismatch: " + page)
        for line in doc.splitlines():
            if line.startswith("## "):
                family, caution = line[3:].strip(), ""
            elif line.startswith("> "):
                caution = line[2:].strip()
            if not line.startswith("| ["):
                continue
            link, tags, look, use, avoid = [s.strip() for s in line.strip("|").split("|")]
            match = ROW.fullmatch(link)
            if not match or not all((family, caution, look, use, avoid)):
                raise ValueError("Incomplete reference: " + line)
            code, title, name = match.groups()
            issues = tags.split("、")
            if not set(issues) <= {"平", "碎", "重复"}:
                raise ValueError("Unknown tag: " + tags)
            if code in ids or not name.startswith(code.lower() + "-") or name not in sources:
                raise ValueError("Check reference ID: " + link)
            ids.add(code)
            src = sources.pop(name)
            if not re.fullmatch(r"\d+\.\d+\.\d+", src["added_in"]) or not src["batch"]:
                raise ValueError("Check version and batch: " + name)
            if digest(FOLDER / name) != src["sha256"]:
                raise ValueError("File changed: " + name)
            families[group, family].append(code)
            copies[src["sha256"]].append(code)
            cards.append(dict(id=code, title=title, group=group, family=family, file=name,
                              tags=issues, look=look, use=use, avoid=caution if avoid == "—" else avoid,
                              original=src["original_name"], size=src["size_px"], frames=int(src["frames"]),
                              added=src["added_in"], batch=src["batch"], featured=code in pairs,
                              checksum=src["sha256"]))
        if len(cards) - start != int(count):
            raise ValueError(f"Update {group} count in gallery.md to {len(cards)-start}")
    if sources:
        raise ValueError("Unlisted: " + ", ".join(sources))
    if set(pairs) - ids:
        raise ValueError("Check comparison IDs: " + ", ".join(sorted(set(pairs) - ids)))
    for c in cards:
        identical = copies[c.pop("checksum")]
        c["copies"] = [code for code in identical if code != c["id"]]
        # Prefer a different view in the same family, never an identical copy.
        family = families[c["group"], c["family"]]
        pos = family.index(c["id"])
        options = family[pos+1:] + family[:pos][::-1]
        neighbor = next((code for code in options if code not in identical), None)
        if neighbor is None:
            neighbor = next((x["id"] for x in cards if x["group"] == c["group"]
                             and x["id"] not in identical), None)
        c["partner"], c["hint"] = pairs.get(c["id"], (neighbor, ""))
    return cards


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="Refresh embedded gallery data")
    parser.add_argument("--source", type=Path, help="Optional original folder to verify by name and SHA-256")
    args = parser.parse_args()
    try:
        cards = read_cards()
        if args.source:
            check_source(args.source)
        page = ROOT / "gallery.html"
        html = page.read_text(encoding="utf-8")
        head, marker, rest = html.partition(START)
        data, closing, tail = rest.partition(END)
        if not marker or not closing:
            raise ValueError("Missing HTML catalog")
        if args.sync:
            payload = json.dumps(cards, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
            with page.open("w", encoding="utf-8", newline="\n") as f:
                f.write(head + marker + "\n" + payload + "\n" + closing + tail)
        elif json.loads(data) != cards:
            raise ValueError("Gallery out of date. Run catalog.py --sync")
        print("CATALOG_OK", len(cards), "references,", len({c["group"] for c in cards}), "groups,",
              sum(c["featured"] for c in cards), "featured")
    except (OSError, ValueError, KeyError) as exc:
        print("CATALOG_FAILED", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
