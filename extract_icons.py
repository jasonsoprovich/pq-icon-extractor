"""
pq-icon-extractor

Extract individual 40x40 PNG icons from EverQuest spell and item sprite
sheets (spells##.tga, dragitem*.tga, dragitem*.dds).

Python port of Shendare's EQIconExtractor (C# / WinForms):
https://github.com/Shendare/EQIconExtractor
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterator

from PIL import Image

ICON_W = 40
ICON_H = 40
ICONS_PER_SHEET = 36
ITEM_INDEX_OFFSET = 500

SPELL_EXTS = (".tga", ".dds")
ITEM_EXTS = (".tga", ".dds")


def _find_sprite_root(start: Path) -> Path:
    """Locate the folder that actually contains the sprite sheets.

    Modern EQ installs keep them in the game root. Classic / TAKP / private
    servers tuck them inside `uifiles/default/` (or another UI skin folder).
    """
    if any((start / f"spells01{ext}").exists() for ext in SPELL_EXTS):
        return start
    if any((start / f"dragitem1{ext}").exists() for ext in ITEM_EXTS):
        return start

    for candidate in (start / "uifiles" / "default", start / "uifiles"):
        if candidate.is_dir():
            for sub in (candidate, *sorted(p for p in candidate.iterdir() if p.is_dir())):
                if any((sub / f"spells01{ext}").exists() for ext in SPELL_EXTS):
                    return sub
                if any((sub / f"dragitem1{ext}").exists() for ext in ITEM_EXTS):
                    return sub
    return start


def _resolve(eq_dir: Path, stem: str, exts: tuple[str, ...]) -> Path | None:
    for ext in exts:
        p = eq_dir / f"{stem}{ext}"
        if p.exists():
            return p
    return None


def _slice_row_major(img: Image.Image) -> Iterator[Image.Image]:
    """Spell-icon order: left-to-right, then top-to-bottom.

    Bounds match the original tool exactly: stop a row when the next icon's
    right edge would reach `>= width`, stop the sheet when the next row's
    bottom edge would reach `>= height` (strict-less-than on height).
    """
    w, h = img.size
    x = y = 0
    while (y + ICON_H) < h:
        yield img.crop((x, y, x + ICON_W, y + ICON_H))
        x += ICON_W
        if (x + ICON_W) >= w:
            x = 0
            y += ICON_H


def _slice_col_major(img: Image.Image) -> Iterator[Image.Image]:
    """Item-icon order: top-to-bottom, then left-to-right (same bounds as above)."""
    w, h = img.size
    x = y = 0
    while (x + ICON_W) < w:
        yield img.crop((x, y, x + ICON_W, y + ICON_H))
        y += ICON_H
        if (y + ICON_H) >= h:
            y = 0
            x += ICON_W


def extract_spells(eq_dir: Path, out_dir: Path, verbose: bool) -> int:
    total = 0
    for sheet in range(100):
        path = _resolve(eq_dir, f"spells{sheet + 1:02d}", SPELL_EXTS)
        if path is None:
            continue
        with Image.open(path) as img:
            img.load()
            count = 0
            for idx, icon in enumerate(_slice_row_major(img)):
                icon.save(out_dir / f"{sheet * ICONS_PER_SHEET + idx}.png")
                count += 1
        total += count
        if verbose:
            print(f"  {path.name} -> {count} icons")
    return total


def extract_items(eq_dir: Path, out_dir: Path, verbose: bool) -> int:
    total = 0
    for sheet in range(500):
        path = _resolve(eq_dir, f"dragitem{sheet + 1}", ITEM_EXTS)
        if path is None:
            continue
        with Image.open(path) as img:
            img.load()
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            count = 0
            for idx, icon in enumerate(_slice_col_major(img)):
                icon.save(
                    out_dir
                    / f"{sheet * ICONS_PER_SHEET + idx + ITEM_INDEX_OFFSET}.png"
                )
                count += 1
        total += count
        if verbose:
            print(f"  {path.name} -> {count} icons")
    return total


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pq-icon-extractor",
        description=(
            "Extract individual 40x40 PNG icons from EverQuest spell/item "
            "sprite sheets. Works on modern EQ, classic/TAKP, and private "
            "servers like Project Quarm."
        ),
    )
    parser.add_argument(
        "-i", "--input", required=True, type=Path,
        help="EverQuest game folder (the script also looks in uifiles/default/).",
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path,
        help="Folder where individual PNG icons will be written.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Print per-sheet progress.",
    )
    args = parser.parse_args(argv)

    if not args.input.is_dir():
        parser.error(f"input folder not found: {args.input}")

    sprite_root = _find_sprite_root(args.input)
    if sprite_root != args.input:
        print(f"Found sprite sheets in: {sprite_root}")

    args.output.mkdir(parents=True, exist_ok=True)

    print("Extracting spell icons...")
    spells = extract_spells(sprite_root, args.output, args.verbose)
    print("Extracting item icons...")
    items = extract_items(sprite_root, args.output, args.verbose)

    print()
    print(f"Spell icons extracted: {spells}")
    print(f"Item icons extracted:  {items}")
    print(f"Output folder:         {args.output}")

    if spells == 0 and items == 0:
        print(
            "\nNo sprite sheets found. Expected files like spells01.tga or "
            "dragitem1.tga/.dds in the input folder or uifiles/default/.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
