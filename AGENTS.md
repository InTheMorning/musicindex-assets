# musicindex-assets

## What This Repository Is

This repository holds the shared assets of five apps: musicindex.org,
musicindex-studio, HitIt, Rainbrook and Rainbrook for Android. The assets are
the brand files, the Figtree font, the Lucide icons of the apps, two custom
icons, one changed Material icon, the icon map and the design tokens. It has no app code.

The musicindex repository owns each rule about these assets. Its ADR 0022
makes this repository the one place for the assets. Its ADR 0147 adds the two
phone apps. ADR 0020 and ADR 0021
give the rules for the tokens, the shapes and the art. This repository states
no rule of its own.

## Where The Work Stands

- Created on 2026-10-24 from the copies in `../musicindex/assets`,
  `../musicindex-studio/crates/api/ui/assets` and `../v4vmm/src/assets`. The
  copies in the apps were identical to these files on that day.
- HitIt also holds `src/assets/music_network_logo_vectorized.svg`. It has the
  bytes of `brand/musicindex-lockup-primary.svg` and another name, so
  `scripts/check.py compare` does not find it.
- Studio and HitIt keep a copy of `tokens/tokens.json`. A test in each app
  compares the app's type dot and entity colors with its copy. musicindex.org
  runs `css_findings` of `scripts/check.py` through its own guard before each commit
  and deploy (musicindex ADR 0046).
- `tokens.json` has three text tables: `type.desktop` (macOS), `type.web`
  (musicindex ADR 0029 R-SCALE-2) and `type.touch` (iOS). `scripts/check.py
  css` also compares the `--text-*` tokens of a page with `type.web` and
  `type.touch`, and refuses a free `font-size`. Studio has the same check as a
  Node test. For the other files, the apps keep their earlier copies.
- On 2026-10-24, 43 Lucide icons were added for the mockups of the research
  repository. The mockups show the screens of the journeys, for example
  settings, folders, upload, the inbox and the trash. The apps do not use
  them yet. They come from the package `lucide-static` 1.43.0 of the npm
  registry. As for the first 39 icons, the license comment and the class
  attribute are removed.
- No Lucide icon is changed yet. `icons/CHANGES.md` does not exist until the
  first change.
- The HitIt, Rainbrook and Studio app icons and marks are in `brand/`, with
  the names `hitit-*`, `rainbrook-*` and `studio-*`. Each app keeps a copy.
  Rainbrook copies `rainbrook-icon-square-1024.png` as its AppIcon file.
  Rainbrook for Android converts the mark into the vector XML of its adaptive
  icon, so `compare` cannot examine that icon.
- `icons/map.json` gives the Lucide name, the SF Symbol name and the Material
  Symbol name of each icon meaning (musicindex ADR 0147 R-ASSETS-3). It also gives
  the shape in words and each drawing of the two phone apps (musicindex ADR 0148
  R-UICHECK-10). It holds no rule. The name `replay_15` is not in Material Symbols. It is the file
  `icons/material/replay_15.svg` (R-ASSETS-3 item 7). Rainbrook uses SF Symbols, and Rainbrook for Android uses
  Material Symbols. Lucide stays the icon set of the other three apps. The
  musicindex website session keeps the map.
- `scripts/copies.json` gives each copy that has a different name than its
  asset. `compare` examines those copies too.

## Working Rules

These rules are advisory. musicindex ADR 0022 owns them.

- Run `python3 scripts/check.py write` in the same commit as each change of a
  file. Then run `python3 scripts/check.py verify`.
- Run `python3 scripts/test_check.py` after each change of `scripts/check.py`
  or `scripts/copies.json` (musicindex ADR 0147 R-ASSETS-4).
- After a change of `icons/map.json`, run `python3 scripts/check.py compare
  ../rainbrook-android`. It finds a Material name or a drawing with no file.
- For each new or changed entry of `icons/map.json`, write a sheet with
  `scripts/icon_map_sheet.py`. Compare each picture with the field `shape`
  (musicindex ADR 0148 R-UICHECK-10 item 3).
- Run `python3 scripts/preview.py` in the same commit as each change of an
  icon or a brand file. It writes `previews/icons.svg`, `previews/brand.svg`
  and `previews/apps.svg`.
- Keep `icons/lucide/LICENSE-LUCIDE` with the Lucide icons. Record each
  changed Lucide icon in `icons/CHANGES.md`.
- Do not add a file under `brand/` without the permission of the operator.
- Each file is all rights reserved (`LICENSE`), except Figtree (OFL), the
  Lucide icons (ISC and MIT) and `icons/material/` (Apache-2.0). Do not put a file with an open license in
  another folder.
- Write prose in ASD-STE100 Simplified Technical English.
