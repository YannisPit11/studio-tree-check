"""Inspect Roblox XML exports without executing embedded scripts."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


def inspect(data):
    if b'\0' in data or re.search(br'<!DOCTYPE', data, re.I):
        raise ValueError("Expected UTF-8 XML without a DTD")
    root = ET.fromstring(data.decode("utf-8-sig"))
    if root.tag != "roblox":
        raise ValueError("Expected a Roblox XML export")

    items = list(root.iter("Item"))
    ids = Counter(i.get("referent") for i in items if i.get("referent"))
    issues = [f"Repeated referent {key!r}" for key, n in ids.items() if n > 1]
    scripts = []
    stack = [(root, "")]
    while stack:
        parent, path = stack.pop()
        names = Counter()
        for item in parent.findall("Item"):
            kind = item.get("class", "?")
            name = item.findtext("Properties/*[@name='Name']", kind)
            names[name] += 1
            here = f"{path}/{name}"
            if names[name] == 2:
                issues.append(f"Duplicate sibling name at {here!r}")
            if kind in ("Script", "LocalScript", "ModuleScript"):
                scripts.append(f"{kind} at {here!r}")
            for ref in item.findall("Properties/Ref"):
                target = (ref.text or "").strip()
                if target and target != "null" and target not in ids:
                    issues.append(f"Missing target {target!r} for {here!r}.{ref.get('name')!r}")
            stack.append((item, here))
    return len(items), scripts, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exports", nargs="+", type=Path)
    args = parser.parse_args()
    status = 0
    for file in args.exports:
        try:
            count, scripts, issues = inspect(file.read_bytes())
        except (OSError, ValueError, ET.ParseError) as error:
            print(f"{file}: {error}", file=sys.stderr)
            status = 2
            continue
        print(f"{file}: instances={count}, scripts={len(scripts)}, warnings={len(issues)}")
        for line in scripts + issues:
            print("  " + line)
        if issues:
            status = max(status, 1)
    return status


if __name__ == "__main__":
    sys.exit(main())
