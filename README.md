# musicindex-assets

The shared assets of the Music Index apps: musicindex.org,
musicindex-studio, HitIt, Rainbrook and Rainbrook for Android.

![The Music Index lockup and the mark shape](previews/brand.svg)

![The icons of the apps](previews/icons.svg)

![The app icons](previews/apps.svg)

| Folder | Contents | License |
| --- | --- | --- |
| `brand/` | The logo mark, the mark shape, the lockups, the favicons, the brand pack, and the HitIt, Rainbrook and Studio app icons and marks | All rights reserved (`LICENSE`) |
| `fonts/figtree/` | Figtree: two `woff2` subsets for the web apps, four `ttf` weights for HitIt | SIL Open Font License 1.1 (`fonts/figtree/OFL.txt`) |
| `icons/lucide/` | 82 Lucide 1.43.0 icons that the apps use, without changes | ISC, and MIT for the icons from Feather (`icons/lucide/LICENSE-LUCIDE`) |
| `icons/custom/` | Icons that Lucide does not have: the RSS and Nostr badges | All rights reserved (`LICENSE`) |
| `icons/material/` | `replay_15`: Material Symbols has no such icon, so it is made from `replay_10` and `replay_5` | Apache License 2.0 (`icons/material/LICENSE-MATERIAL`) |
| `icons/map.json` | The Lucide, SF Symbol and Material Symbol name of each icon meaning. It holds names only | All rights reserved (`LICENSE`) |
| `tokens/tokens.json` | The colors, the shapes, the font and the icon set of the apps | All rights reserved (`LICENSE`) |
| `manifest.json` | The SHA-256 and the license of each file | All rights reserved (`LICENSE`) |

musicindex owns the rules for these assets: ADR 0003, ADR 0012, ADR 0020,
ADR 0021, ADR 0022 and ADR 0147 of the musicindex repository. A change of a value or a
file needs a decision there first.

## How An App Uses The Assets

Each app keeps copies of the files that it needs. Copy a file from this
repository. Do not change the copy.

Use these commands to check the copies:

```sh
python3 scripts/check.py verify
python3 scripts/check.py compare ../musicindex-studio/crates/api/ui/assets
```

`verify` compares the files of this repository with `manifest.json`.
`compare` finds each file in the given folder that has the name of an asset,
and each copy that `scripts/copies.json` names. It exits with 1 when the bytes
are different. A phone app runs it on its own folders, for example
`python3 scripts/check.py compare ../xcode/rainbrook/Rainbrook`.

`css` compares the entity colors and the type dot of a CSS file or an HTML
file with `tokens/tokens.json` (musicindex ADR 0032):

```sh
python3 scripts/check.py css ../musicindex/search.html
```

## Previews

GitHub shows an SVG file at the size that the file states, and it draws
`currentColor` as black. A Lucide icon is 24 px and uses `currentColor`, so
the icon files look small on GitHub, and almost invisible on its dark theme.
The apps need the files as they are.

`previews/` holds two sheets that show the assets larger, on their own
background. They are not assets. Run `python3 scripts/preview.py` after each
change of an icon or a brand file.

## Changed Lucide Icons

You can change a Lucide icon. The ISC and MIT licenses permit it, but the
notice in `icons/lucide/LICENSE-LUCIDE` must stay with the files. The change
itself is all rights reserved (`LICENSE`).

- Keep a changed icon in `icons/lucide/` with its Lucide name.
- Record the change in `icons/CHANGES.md`: the icon, the change and the
  reason.
- A new icon that Lucide does not have goes in `icons/custom/`.
