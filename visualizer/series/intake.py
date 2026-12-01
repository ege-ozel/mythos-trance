"""Copy downloaded pictures to a god's layer folder, after checking that they key."""
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.assets import load_layer
from visualizer.series.manifest import God, LayerSpec

_PICTURES = (".png", ".jpg", ".jpeg", ".webp")
_SIZE_SLACK = 8  # pixels; ChatGPT often returns 1671 for 1672
_GREY = 6  # a black screen brighter than this leaves a veil


@dataclass(frozen=True)
class Taken:
    file: str
    source: str
    size: tuple
    coverage: float  # share of the picture that stays visible after keying
    box: tuple  # x0, y0, x1, y1 of that visible part, to check the placement by
    warnings: list


@dataclass
class Report:
    taken: list = field(default_factory=list)
    kept: list = field(default_factory=list)  # already there, left alone
    missing: list = field(default_factory=list)


def candidates(folder: Path) -> list[Path]:
    """The pictures in `folder`, oldest first."""
    found = [path for path in Path(folder).iterdir()
             if path.is_file() and path.suffix.lower() in _PICTURES]
    return sorted(found, key=lambda path: (path.stat().st_mtime, path.name))


def _rgb(path: Path) -> np.ndarray:
    with Image.open(path) as source:
        return np.asarray(source.convert("RGB")).astype(np.int16)


def _green_share(rgb: np.ndarray) -> float:
    return float(((rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])) > 150).mean())


def guess_key(path: Path) -> str:
    """How the background looks painted. A hint only: a night sky also looks 'black'."""
    rgb = _rgb(path)
    if _green_share(rgb) >= 0.05:
        return "green"
    return "black" if (rgb.max(axis=2) < 24).mean() >= 0.25 else "opaque"


def _check(god: God, layer: LayerSpec, source: Path) -> Taken:
    try:
        rgba = load_layer(source, layer.key)
        rgb = _rgb(source)
        if layer.key == "opaque" and _green_share(rgb) >= 0.05:
            raise ValueError("this layer must fill the picture, but it has a green screen")
    except (ValueError, OSError) as error:
        raise ValueError(f"{layer.file} <- {source.name}: {error}") from None

    height, width = rgb.shape[:2]
    warnings = []
    if max(abs(width - god.canvas[0]), abs(height - god.canvas[1])) > _SIZE_SLACK:
        warnings.append(f"boyut {width}x{height}, tuval {god.canvas[0]}x{god.canvas[1]}: "
                        "yerleşim kayabilir")
    if layer.key == "black":
        light = rgb.max(axis=2)
        grey = float(np.median(light[light < 24]))
        if grey > _GREY:
            warnings.append(f"fon tam siyah değil (ortanca {grey:.0f}): hafif perde kalır")
    solid = rgba[..., 3] > 127
    rows, columns = np.nonzero(solid)
    box = ((int(columns.min()), int(rows.min()), int(columns.max()) + 1, int(rows.max()) + 1)
           if len(rows) else (0, 0, 0, 0))
    return Taken(layer.file, str(source), (width, height), float(solid.mean()), box, warnings)


def _by_name(layer: LayerSpec, pictures: list) -> Path | None:
    """The newest picture called like the layer; browsers add ' (1)' to a repeat."""
    stem = Path(layer.file).stem
    named = [path for path in pictures if path.stem.split(" (")[0] == stem]
    return named[-1] if named else None


def take_in(god: God, folder: Path, target: Path | None = None, mapping: dict | None = None,
            in_order: bool = False, replace: bool = False) -> Report:
    """Copy layers from `folder` to `target`. Nothing is moved, and all or nothing is copied.

    A picture belongs to a layer if `mapping` says so ({layer file: file in folder}),
    or it carries the layer's file name. With `in_order`, the newest pictures are
    given, oldest first, to the layers that are still missing, in manifest order.
    """
    folder = Path(folder)
    target = Path(target) if target else god.layers_dir
    if not folder.is_dir():
        raise FileNotFoundError(f"folder not found: {folder}")
    mapping = mapping or {}
    unknown = set(mapping) - {layer.file for layer in god.layers}
    if unknown:
        raise ValueError(f"no such layer: {', '.join(sorted(unknown))}")

    report = Report()
    wanted = []
    for layer in god.layers:
        if (target / layer.file).is_file() and not replace:
            report.kept.append(layer.file)
        else:
            wanted.append(layer)

    pictures = candidates(folder)
    chosen = {}
    if in_order:
        open_layers = [layer for layer in wanted if layer.file not in mapping]
        if len(pictures) < len(open_layers):
            raise ValueError(f"--in-order needs {len(open_layers)} pictures, "
                             f"found {len(pictures)} in {folder}")
        newest = pictures[len(pictures) - len(open_layers):]
        chosen = {layer.file: path for layer, path in zip(open_layers, newest)}
    for layer in wanted:
        if layer.file in mapping:
            source = folder / mapping[layer.file]
            if not source.is_file():
                raise FileNotFoundError(f"picture not found: {source}")
            chosen[layer.file] = source
        elif not in_order and (source := _by_name(layer, pictures)):
            chosen[layer.file] = source

    checked = [(_check(god, layer, chosen[layer.file]), chosen[layer.file])
               for layer in wanted if layer.file in chosen]
    for item, source in checked:
        target.mkdir(parents=True, exist_ok=True)
        if source.suffix.lower() == ".png":
            shutil.copy2(source, target / item.file)
        else:
            with Image.open(source) as picture:
                picture.save(target / item.file, "PNG")
        report.taken.append(item)
    report.missing = [layer.file for layer in wanted if layer.file not in chosen]
    return report
