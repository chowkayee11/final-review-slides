"""Build a local source inventory. Pass the complete input set on every run."""
import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path
from xml.etree import ElementTree


def count(path):
    if path.suffix.lower() == ".pptx":
        with zipfile.ZipFile(path) as z:
            tree = ElementTree.fromstring(z.read("ppt/presentation.xml"))
            return len(tree.findall("./{*}sldIdLst/{*}sldId"))
    if path.suffix.lower() == ".pdf":
        result = subprocess.check_output(["pdfinfo", str(path.resolve())])
        match = re.search(rb"(?m)^Pages:\s+(\d+)", result)
        if match:
            return int(match[1])
    raise ValueError(f"Cannot count {path}")


def update(target, paths):
    previous = json.loads(target.read_text(encoding="utf-8-sig"))["sources"] if target.exists() else {}
    current = {}
    for path in paths:
        sid = path.name
        if sid in current:
            raise ValueError(f"Ambiguous filename {sid}")
        pages = count(path)
        if pages < 1:
            raise ValueError(f"Empty input {sid}")
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1048576), b""):
                digest.update(block)
        old = previous.get(sid, {})
        same = old.get("sha256") == digest.hexdigest() and old.get("pages") == pages
        current[sid] = dict(pages=pages, sha256=digest.hexdigest(),
                            visual_required=old["visual_required"] if same else list(range(1, pages+1)))
        print("unchanged" if same else "reprocess", sid)
    for sid in previous.keys() - current.keys():
        print("absent", sid)
    temp = target.with_suffix(".json.tmp")
    temp.write_text(json.dumps({"sources":current}, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("inputs", nargs="+", type=Path)
    args = parser.parse_args()
    update(args.manifest, args.inputs)
