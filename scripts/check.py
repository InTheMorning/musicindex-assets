#!/usr/bin/env python3
"""Check the asset manifest, or compare the copies of an app with it.

Usage:
  check.py write              Write manifest.json from the files of this repository.
  check.py verify             Exit with 1 when a file differs from manifest.json, or
                              when an entry of icons/map.json has no shape.
  check.py compare DIR...     For each file in DIR that has the name of an asset,
                              or a path of scripts/copies.json, exit with 1 when
                              its bytes differ from the asset. For a folder that
                              holds the drawables of Rainbrook for Android, also
                              exit with 1 when a Material name or a drawing of
                              icons/map.json has no file there.
  check.py css FILE...        Exit with 1 when the CSS tokens of FILE differ from
                              tokens/tokens.json (musicindex ADR 0032 R-DOT-2 and
                              ADR 0029 R-SCALE-1), or when FILE has a free text size.

An app keeps copies of the assets. Run `compare` on the folder of the copies,
for example `check.py compare ../musicindex-studio/crates/api/ui/assets`.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MANIFEST = os.path.join(ROOT, "manifest.json")
# A copy with a different name than its asset, for example the AppIcon file of an
# iPhone app (musicindex ADR 0147). The key is the end of the path of the copy.
COPIES = os.path.join(ROOT, "scripts", "copies.json")
MAP = os.path.join(ROOT, "icons", "map.json")
# The folder of the Material icons and the drawings of Rainbrook for Android.
DRAWABLES = "app/src/main/res/drawable"
FOLDERS = ("brand", "fonts", "icons", "tokens")
LICENSES = {
    "brand": "All rights reserved (LICENSE)",
    "fonts": "SIL Open Font License 1.1 (fonts/figtree/OFL.txt)",
    "icons/lucide": "ISC, with MIT for the Feather-derived icons (icons/lucide/LICENSE-LUCIDE)",
    "icons/custom": "All rights reserved (LICENSE)",
    "icons/material": "Apache License 2.0 (icons/material/LICENSE-MATERIAL)",
    "icons/map.json": "All rights reserved (LICENSE)",
    "tokens": "All rights reserved (LICENSE)",
}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def license_of(rel):
    for prefix in sorted(LICENSES, key=len, reverse=True):
        if rel == prefix or rel.startswith(prefix + "/"):
            return LICENSES[prefix]
    return "unknown"


def scan():
    files = {}
    for folder in FOLDERS:
        for base, _, names in os.walk(os.path.join(ROOT, folder)):
            for name in sorted(names):
                path = os.path.join(base, name)
                rel = os.path.relpath(path, ROOT)
                files[rel] = {"sha256": sha256(path), "bytes": os.path.getsize(path), "license": license_of(rel)}
    return dict(sorted(files.items()))


def holds(folder, rel):
    """True when the folder is in the path of rel, or holds its first folder.

    For example, the folder Rainbrook holds the copy
    Rainbrook/Assets.xcassets/AppIcon.appiconset/icon.png, and so does the
    folder that holds Rainbrook.
    """
    parts = rel.split("/")[:-1]
    full = os.path.abspath(folder).replace(os.sep, "/").split("/")
    for n in range(1, len(parts) + 1):
        if full[-n:] == parts[:n]:
            return True
    return bool(parts) and os.path.isdir(os.path.join(folder, parts[0]))


def no_shape(icons):
    """Give the meaning of each entry that has no shape (musicindex ADR 0148 R-UICHECK-10)."""
    return [icon["meaning"] for icon in icons if not str(icon.get("shape") or "").strip()]


def android_files(icon):
    """Give the drawable files of Rainbrook for Android for one entry of icons/map.json."""
    files = [icon["android_drawing"]] if icon.get("android_drawing") else []
    if icon.get("material"):
        fill = icon.get("material_fill")
        if fill is not True:
            files.append(icon["material"] + "_default.xml")
        if fill in (True, "selected"):
            files.append(icon["material"] + "_fill1.xml")
    return files


def drawables(folder):
    """Give the drawable folder of Rainbrook for Android that folder is or holds, or None."""
    full = os.path.abspath(folder)
    if full.replace(os.sep, "/").endswith("/" + DRAWABLES):
        return full
    path = os.path.join(full, *DRAWABLES.split("/"))
    return path if os.path.isdir(path) else None


def css_values(text, name):
    return {v.strip().lower() for v in re.findall(r"(?<![\w-])" + re.escape(name) + r"\s*:\s*([^;}]+)", text)}


# A text size that is not a free size: a text token, a size relative to the
# text around it. A clamp() size is a free size (musicindex ADR 0046 R-GUARD-2).
ALLOWED_SIZE = re.compile(r"^(var\(--text-[a-z0-9-]+\)|[0-9.]+em|inherit)$")


def free_sizes(text):
    # Keep the line breaks of a comment, so that each line number stays correct.
    text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)
    found = []
    for match in re.finditer(r"(?<![\w-])font-size\s*:\s*([^;}]+)", text):
        value = match.group(1).strip()
        if not ALLOWED_SIZE.match(value):
            found.append((text.count("\n", 0, match.start()) + 1, value))
    return found


def css_findings(path):
    """Give (check, line, message) for each difference between the CSS of path and tokens.json."""
    tokens = json.load(open(os.path.join(ROOT, "tokens", "tokens.json"), encoding="utf-8"))
    dot = tokens["shape"]["type-dot"]
    want = {f"--c-{kind}": {tokens["entity"]["dark"][kind].lower(), tokens["entity"]["light"][kind].lower()}
            for kind in tokens["entity"]["dark"]}
    want["--dot-size"] = {f"{dot['size-px']}px"}
    want["--dot-ring"] = {f"{dot['hollow-ring-px']}px"}
    for style, (size, _, _) in tokens["type"]["web"].items():
        want[f"--text-{style}"] = {f"{size}px", f"{tokens['type']['touch'][style][0]}px"}
    text = open(path, encoding="utf-8").read()
    found = []
    for name, values in want.items():
        got = css_values(text, name)
        if got != values:
            found.append(("differs", 0, f"differs: {path} gives {name} as {sorted(got) or 'nothing'}, tokens.json gives {sorted(values)}"))
    for line, value in free_sizes(text):
        found.append(("free size", line, f"free size: {path}:{line} gives font-size: {value}"))
    return found


def check_css(paths):
    bad = 0
    for path in paths:
        found = css_findings(path)
        for _, _, message in found:
            print(message)
        bad += len(found)
        if not found:
            print(f"same: {path} has the entity colors, the type dot and the text styles of tokens.json")
    if bad:
        print("musicindex ADR 0032 R-DOT-2: an app keeps the entity colors and the type dot of tokens.json.")
        print("musicindex ADR 0029 R-SCALE-1: each text size is a text style. Use var(--text-<style>), with the")
        print("type.web size by default and the type.touch size in @media (pointer: coarse).")
        print("Change the CSS token to the tokens.json value, or change tokens.json through a musicindex decision record.")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "write":
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump({"files": scan()}, f, indent=2)
            f.write("\n")
        print(f"manifest.json: {len(scan())} files")
        return
    if cmd == "css":
        check_css(sys.argv[2:])
        return
    manifest = json.load(open(MANIFEST, encoding="utf-8"))["files"]
    if cmd == "verify":
        now = scan()
        bad = sorted(set(now) ^ set(manifest)) + [k for k in now if k in manifest and now[k]["sha256"] != manifest[k]["sha256"]]
        for k in bad:
            print(f"differs: {k}")
        if bad:
            print("Run `scripts/check.py write` in the same commit as the change of the asset.")
            sys.exit(1)
        empty = no_shape(json.load(open(MAP, encoding="utf-8"))["icons"])
        for meaning in empty:
            print(f"no shape: icons/map.json, {meaning}")
        if empty:
            print("musicindex ADR 0148 R-UICHECK-10: write the shape of the icon in words in the field shape.")
            sys.exit(1)
        print(f"{len(now)} files agree with manifest.json")
        return
    if cmd == "compare":
        by_name = {}
        for rel, info in manifest.items():
            by_name.setdefault(os.path.basename(rel), []).append((rel, info["sha256"]))
        renamed = json.load(open(COPIES, encoding="utf-8"))["renamed"]
        icons = json.load(open(MAP, encoding="utf-8"))["icons"]
        bad = no_file = 0
        for folder in sys.argv[2:]:
            drawable = drawables(folder)
            for icon in icons if drawable else []:
                for name in android_files(icon):
                    if not os.path.isfile(os.path.join(drawable, name)):
                        no_file += 1
                        print(f"no file: {drawable} has no {name} for the meaning {icon['meaning']!r} of icons/map.json")
            expected = [rel for rel in renamed if holds(folder, rel)]
            found = set()
            for base, _, names in os.walk(folder):
                for name in sorted(names):
                    path = os.path.join(base, name)
                    full = os.path.abspath(path).replace(os.sep, "/")
                    tail = [rel for rel in renamed if full.endswith("/" + rel)]
                    if tail:
                        found.add(tail[0])
                        asset = renamed[tail[0]]
                        if sha256(path) == manifest[asset]["sha256"]:
                            print(f"same: {path} = {asset}")
                        else:
                            bad += 1
                            print(f"differs: {path} is a copy of {asset} (scripts/copies.json), but has other bytes")
                        continue
                    if name not in by_name:
                        continue
                    digest = sha256(path)
                    matches = [rel for rel, h in by_name[name] if h == digest]
                    if matches:
                        print(f"same: {path} = {matches[0]}")
                    else:
                        bad += 1
                        print(f"differs: {path} has the name of {by_name[name][0][0]}, but other bytes")
            for rel in expected:
                if rel not in found:
                    bad += 1
                    print(f"missing: {folder} holds the folders of {rel} (scripts/copies.json), but not the copy")
        if bad:
            print("musicindex ADR 0147 R-ASSETS-4: copy the asset from musicindex-assets to the path of the app, or")
            print("change the asset or scripts/copies.json through a musicindex decision record.")
        if no_file:
            print("musicindex ADR 0148 R-UICHECK-10: correct the name in icons/map.json, or add the file to the app.")
        if bad or no_file:
            sys.exit(1)
        return
    print(__doc__)
    sys.exit(2)


if __name__ == "__main__":
    main()
