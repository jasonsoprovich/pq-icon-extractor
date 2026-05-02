# pq-icon-extractor

A small command-line tool that extracts individual **40×40 PNG icons** from EverQuest spell and item sprite sheets.

Works on modern EverQuest, classic / [TAKP](https://www.takproject.net/) installs, and private servers like [Project Quarm](https://www.projectquarm.com/) — anywhere the standard `spells##.tga` and `dragitem*.tga` / `dragitem*.dds` sprite sheets ship.

This is a Python port of [Shendare/EQIconExtractor](https://github.com/Shendare/EQIconExtractor) (C# / WinForms). The original Windows executable can be flaky on modern systems; this version runs anywhere Python and Pillow do.

## What it produces

For each sheet found, every 40×40 cell is written as its own `.png` file in the output folder, named by EverQuest's icon-ID convention:

| Source sheet               | Output file names | Count per sheet |
| -------------------------- | ----------------- | --------------- |
| `spells01.tga` …           | `0.png`, `1.png`, … | 36              |
| `dragitem1.tga` / `.dds` … | `500.png`, `501.png`, … | 36              |

Spell sheets are sliced **row-major** (left → right, then top → bottom). Item sheets are sliced **column-major** (top → bottom, then left → right). This matches the original tool's ordering exactly so the resulting icon IDs line up with anything that already references them.

## Requirements

- Python 3.10 or newer
- [Pillow](https://pillow.readthedocs.io/) 9.0 or newer (handles TGA natively and DXT1/3/5 DDS)

## Install

```bash
git clone git@github.com:jasonsoprovich/pq-icon-extractor.git
cd pq-icon-extractor
pip install -r requirements.txt
```

## Usage

```bash
python extract_icons.py --input  "<EverQuest folder>" \
                       --output "<output folder>"
```

Short flags `-i` and `-o` work too. Add `-v` for per-sheet progress.

### Examples

Modern EQ install (sheets live in the game root):

```bash
python extract_icons.py -i "C:\Games\EverQuest" -o "C:\eq-icons"
```

Classic / TAKP install (sheets live in `uifiles\default\` — the script auto-detects):

```bash
python extract_icons.py -i "E:\Games\EverQuest\TAKPv22" -o "E:\eq-icons"
```

Sample output:

```
Found sprite sheets in: E:\Games\EverQuest\TAKPv22\uifiles\default
Extracting spell icons...
Extracting item icons...

Spell icons extracted: 252
Item icons extracted:  1224
Output folder:         E:\eq-icons
```

## How it finds the sheets

1. Looks directly in the folder you pass with `--input`.
2. If nothing is there, checks `uifiles\default\` and any other UI skin folders under `uifiles\`.
3. The first folder that contains `spells01.*` or `dragitem1.*` wins.

If you have a custom UI skin you want to extract from instead, point `--input` straight at that subfolder.

## Credits

- Original tool & extraction logic: [Shendare (Jon D. Jackson)](https://github.com/Shendare/EQIconExtractor)
- Python port: this repo

## License

[CC0 1.0](LICENSE) — public domain, matching the original project.
