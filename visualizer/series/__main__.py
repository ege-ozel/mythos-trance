"""Command line: print prompts, take in downloaded layers, write a starter scene.

Nothing here talks to a website or an image service.
"""
import argparse
import sys
from pathlib import Path

from visualizer.series.intake import candidates, guess_key, take_in
from visualizer.series.manifest import ROOT, find_manifest, load_god
from visualizer.series.starter import SCENES, draft_scene, placeholders, write_scene

_SHOWN = 10  # pictures listed when none matched


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    try:
        god = load_god(find_manifest(args.god))
        return _COMMANDS[args.command](god, args)
    except (ValueError, OSError) as error:
        print(f"Olmadı: {error}")
        return 2


def _prompts(god, args) -> int:
    print(f"{god.name}: her istekte kapağı ekle ({god.cover.name}).")
    for layer in god.layers:
        if args.layer in (None, layer.file, layer.name):
            print(f"\n== {layer.file}  (fon: {layer.key})\n{god.prompt(layer)}")
    return 0


def _intake(god, args) -> int:
    mapping = {}
    for pair in args.map or []:
        layer, found, source = pair.partition("=")
        if not found:
            raise ValueError(f"--map expects layer=file, got '{pair}'")
        mapping[layer] = source
    report = take_in(god, args.source, args.to, mapping, args.in_order, args.replace)
    for item in report.taken:
        x0, y0, x1, y1 = item.box
        print(f"alındı: {item.file} <- {Path(item.source).name} "
              f"({item.size[0]}x{item.size[1]}, doluluk %{100 * item.coverage:.1f}, "
              f"görünen alan x {x0}-{x1}, y {y0}-{y1})")
        for warning in item.warnings:
            print(f"  uyarı: {warning}")
    for file in report.kept:
        print(f"zaten var, dokunulmadı: {file} (yenilemek için --replace)")
    for file in report.missing:
        print(f"eksik: {file}")
    if report.missing and not report.taken:
        print("\nKlasördeki son görseller (--map katman=dosya ile eşle):")
        for path in candidates(args.source)[-_SHOWN:]:
            print(f"  {path.name}  (fon {guess_key(path)} gibi)")
    return 0


def _scene(god, args) -> int:
    print(f"Hazır: {write_scene(god, args.out, args.force)}")
    return 0


def _draft(god, args) -> int:
    folder = args.out or ROOT / "visualizer" / "out" / god.slug / "taslak-katmanlar"
    scene = args.scene or SCENES / f"{god.slug}.json"
    if not Path(scene).is_file():
        raise FileNotFoundError(f"scene not found: {scene} (önce 'scene' komutu)")
    made = placeholders(god, folder)
    print(f"{len(made)} yer tutucu katman: {folder}")
    print(f"Taslak sahne: {draft_scene(scene, folder)}")
    print("Taslak render için render komutuna --scene ile bu dosyayı ver.")
    return 0


_COMMANDS = {"prompts": _prompts, "intake": _intake, "scene": _scene, "draft": _draft}


def _parser() -> argparse.ArgumentParser:
    god = argparse.ArgumentParser(add_help=False)
    god.add_argument("god", help="gods/ içindeki kısa ad (kayra-han) veya bir JSON yolu")
    parser = argparse.ArgumentParser(prog="python -m visualizer.series")
    commands = parser.add_subparsers(dest="command", required=True)

    prompts = commands.add_parser("prompts", parents=[god], help="katman talimatlarını yazdır")
    prompts.add_argument("--layer", help="yalnız bu katman")

    intake = commands.add_parser("intake", parents=[god], help="indirilen görselleri al")
    intake.add_argument("--from", dest="source", required=True, type=Path,
                        help="indirilen görsellerin klasörü")
    intake.add_argument("--to", type=Path, help="hedef (varsayılan art/katmanlar/<tanrı>)")
    intake.add_argument("--map", action="append", metavar="KATMAN=DOSYA")
    intake.add_argument("--in-order", action="store_true",
                        help="en yeni görselleri indirme sırasıyla eksik katmanlara ver")
    intake.add_argument("--replace", action="store_true", help="var olan katmanın üstüne yaz")

    scene = commands.add_parser("scene", parents=[god], help="başlangıç sahne ayarı yaz")
    scene.add_argument("--out", type=Path)
    scene.add_argument("--force", action="store_true")

    draft = commands.add_parser("draft", parents=[god],
                                help="görseller gelmeden denemek için yer tutucu katmanlar")
    draft.add_argument("--out", type=Path)
    draft.add_argument("--scene", type=Path, help="sahne ayarı (varsayılan scenes/<tanrı>.json)")
    return parser


if __name__ == "__main__":
    sys.exit(main())
