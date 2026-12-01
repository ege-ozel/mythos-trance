"""A first scene file for a god, and stand-in layers to try it before the art exists."""
import copy
import json
import os
from pathlib import Path

from PIL import Image

from visualizer.series.manifest import ROOT, TEMPLATE, God
from visualizer.symbols import MEDALLIONS

SCENES = ROOT / "visualizer" / "scenes"
_FRONT = ("uzak", "ana", "on")  # the drawn symbols go behind these
# Used in turn, so that neighbouring symbols never move together.
_SPINS = (32, -32, 28, -24, 26, -30, 36, -40, 34, -26)
_FLIPS = (11, 13, 9, 15, 12, 14)


def _relative(path: Path, folder: Path) -> str:
    try:
        return Path(os.path.relpath(path, folder)).as_posix()
    except ValueError:  # another Windows drive
        return Path(path).as_posix()


def _symbol(number: int, item: dict) -> dict:
    drift = {"kind": "drift", "y": 4, "period": round(11.0 + 0.6 * number, 1),
             "phase": round(0.37 * number % 1, 2)}
    if item["shape"] in MEDALLIONS:
        turn = {"kind": "spin", "turn": _SPINS[number % len(_SPINS)], "boost": 1.5, "surge": 4}
    else:  # a letter turns about its own axis
        turn = {"kind": "flip", "period": _FLIPS[number % len(_FLIPS)],
                "phase": round(0.23 * number % 1, 2), "surge": 4}
    return dict(item, motions=[turn, drift])


def starter_scene(god: God, scene_path: Path) -> dict:
    """The scene as a dict, with its paths written relative to `scene_path`."""
    width, height = god.canvas
    defaults = copy.deepcopy(TEMPLATE["scene"])
    wanted = copy.deepcopy(god.scene)

    def at(fx: float, fy: float) -> list:
        return [round(fx * width), round(fy * height)]

    layers = []
    for spec in god.layers:
        look = copy.deepcopy(TEMPLATE["roles"][spec.role]["layer"])
        point = at(0.5, 1.0 if look.pop("anchor") == "bottom" else 0.5)
        entry = {"name": spec.name, "file": spec.file, "key": spec.key, **look,
                 "origin": point, "target": point}
        entry.update(wanted.get("layers", {}).get(spec.name, {}))
        layers.append(entry)

    symbols = dict(defaults["symbols"], **wanted.get("symbols", {}))
    if "items" not in wanted.get("symbols", {}):  # the template writes them in shares
        symbols["items"] = [dict(item, at=at(*item["at"]), radius=round(item["radius"] * width))
                            for item in symbols["items"]]
    symbols["items"] = [_symbol(n, item) for n, item in enumerate(symbols["items"])]
    behind = next((i for i, spec in enumerate(god.layers) if spec.role in _FRONT), len(layers))
    layers.insert(behind, {"name": "semboller", "draw": "symbols", **symbols})

    main = next((spec.name for spec in god.layers if spec.role == "ana"), god.layers[-1].name)
    points = {"eye": at(0.5, 0.5), "staff": at(0.5, 0.2), **wanted.get("anchors", {})}
    return {
        "canvas": list(god.canvas),
        "layers_dir": _relative(god.layers_dir, Path(scene_path).parent),
        "cover": _relative(god.cover, Path(scene_path).parent),
        "layers": layers,
        "titles": wanted.get("titles", {"boxes": [[*at(0.06, 0.0), *at(0.94, 0.12)],
                                                  [*at(0.15, 0.75), *at(0.85, 0.93)]]}),
        "anchors": {name: {"layer": main, "at": point} for name, point in points.items()},
        "iris_radius": wanted.get("iris_radius", round(0.045 * width)),
        "bead": wanted.get("bead", at(0.5, 0.94)),
        "spectrum": wanted.get("spectrum", defaults["spectrum"]),
        "accents": dict(defaults["accents"], **wanted.get("accents", {})),
        "motif": wanted.get("motif", defaults["motif"]),
        "motif_height": wanted.get("motif_height", 1.0),
        "colours": dict(defaults["colours"], **wanted.get("colours", {})),
    }


def write_scene(god: God, scene_path: Path | None = None, force: bool = False) -> Path:
    scene_path = Path(scene_path) if scene_path else SCENES / f"{god.slug}.json"
    if scene_path.exists() and not force:
        raise FileExistsError(f"{scene_path.name} exists; hand edits would be lost (--force)")
    scene_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(starter_scene(god, scene_path), ensure_ascii=False, indent=2)
    scene_path.write_text(text + "\n", encoding="utf-8")
    return scene_path


def draft_scene(scene_path: Path, folder: Path) -> Path:
    """A copy of the scene for the stand-ins, in `folder`; the first layer stands still.

    The stand-in sky is the cover, so it must sit exactly under the lifted titles.
    """
    scene_path, folder = Path(scene_path), Path(folder)
    config = json.loads(scene_path.read_text(encoding="utf-8"))
    cover = (scene_path.parent / config["cover"]).resolve()
    centre = [config["canvas"][0] / 2, config["canvas"][1] / 2]
    config["layers"][0].update(scale=1.0, origin=centre, target=centre, motions=[], effects={})
    config["layers_dir"] = "."
    config["cover"] = _relative(cover, folder.resolve())
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "taslak.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def placeholders(god: God, folder: Path) -> list[str]:
    """Stand-in layers: the cover as the sky, nothing in front. Existing files are kept."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    for number, spec in enumerate(god.layers):
        path = folder / spec.file
        if path.exists():
            continue
        if number == 0:
            with Image.open(god.cover) as cover:
                cover.convert("RGB").save(path)
        else:
            Image.new("RGBA", god.canvas, (0, 0, 0, 0)).save(path)
        made.append(spec.file)
    return made
