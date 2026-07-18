"""One-time asset prep: converts source thumbnail PNGs in docs/thumbnails-feeling/
into optimized WebP files under assets/img/. Run with: python scripts/optimize_images.py
"""
import sys
from pathlib import Path

from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SOURCE_DIR = Path(__file__).parent.parent / "docs" / "thumbnails-feeling"
TRACKS_OUT_DIR = Path(__file__).parent.parent / "assets" / "img" / "tracks"
HERO_OUT_PATH = Path(__file__).parent.parent / "assets" / "img" / "hero-tengri.webp"

TRACK_SOURCES = [
    ("tengri", "1.1.1Tengri.png"),
    ("kayra-han", "2.Kayra Han.png"),
    ("ulgen", "3.1.Ülgen.png"),
    ("kuyas", "4.Kuyaş (2).png"),
    ("umay", "5.Umay.png"),
    ("ay-ata", "6.AyAta.png"),
    ("yel-ana", "7.1.YelAna.png"),
    ("mergen", "8.Mergen.png"),
    ("tulpar", "9.Tulpar.png"),
    ("asena", "10.Asena.png"),
    ("kizagan", "11.Kızagan.png"),
    ("albasti", "12.Albastı.png"),
    ("erlik", "13.Erlik.png"),
]

CARD_WIDTH = 640
HERO_WIDTH = 1600


def resized(im, target_width):
    ratio = target_width / im.width
    target_height = round(im.height * ratio)
    return im.resize((target_width, target_height), Image.LANCZOS)


def main():
    TRACKS_OUT_DIR.mkdir(parents=True, exist_ok=True)

    for slug, filename in TRACK_SOURCES:
        src_path = SOURCE_DIR / filename
        with Image.open(src_path) as im:
            im = im.convert("RGB")
            out = resized(im, CARD_WIDTH)
            out_path = TRACKS_OUT_DIR / f"{slug}.webp"
            out.save(out_path, "WEBP", quality=80)
            print(f"{filename} -> {out_path} ({out.width}x{out.height})")

    with Image.open(SOURCE_DIR / "1.1.1Tengri.png") as im:
        im = im.convert("RGB")
        hero = resized(im, HERO_WIDTH)
        hero.save(HERO_OUT_PATH, "WEBP", quality=75)
        print(f"hero -> {HERO_OUT_PATH} ({hero.width}x{hero.height})")


if __name__ == "__main__":
    main()
