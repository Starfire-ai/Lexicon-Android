#!/usr/bin/env python3
"""Prepare high-resolution Lexora legacy and adaptive Android icon assets."""
from pathlib import Path
from PIL import Image

root = Path("resources")
source = Image.open(root / "icon-source.jpg").convert("RGBA")
if source.width != source.height:
    side = min(source.size)
    left = (source.width - side) // 2
    top = (source.height - side) // 2
    source = source.crop((left, top, left + side, top + side))
source = source.resize((1024, 1024), Image.Resampling.LANCZOS)
source.save(root / "icon.png", format="PNG", optimize=True)
store = Path("store")
store.mkdir(exist_ok=True)
source.resize((512, 512), Image.Resampling.LANCZOS).save(store / "icon-512.png", format="PNG", optimize=True)

# Keep the complete supplied mark inside Android's adaptive-icon safe area.
foreground = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
mark = source.resize((900, 900), Image.Resampling.LANCZOS)
foreground.alpha_composite(mark, ((1024 - 900) // 2, (1024 - 900) // 2))
foreground.save(root / "icon-foreground.png", format="PNG", optimize=True)

# A clean brand-blue adaptive background sits behind the supplied foreground.
background = Image.new("RGBA", (1024, 1024), (5, 48, 154, 255))
background.save(root / "icon-background.png", format="PNG", optimize=True)

for name in ("icon.png", "icon-foreground.png", "icon-background.png"):
    im = Image.open(root / name)
    if im.size != (1024, 1024):
        raise SystemExit(f"Invalid generated launcher asset: {name} {im.size}")
print("Prepared 1024x1024 Lexora legacy and adaptive launcher assets.")
