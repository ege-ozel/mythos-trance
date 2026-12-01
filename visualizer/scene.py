"""A scene is a stack of layers described in JSON, plus titles and accent anchors."""
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from visualizer.assets import extract_symbols, extract_titles, load_layer, split_sprites
from visualizer.colours import STATES
from visualizer.motif import MOST_MOTIFS, MOTIFS
from visualizer.symbols import SUPERSAMPLE, draw_symbol

_TOP_KEYS = ("canvas", "layers_dir", "cover", "layers", "titles", "anchors", "iris_radius",
             "bead", "spectrum", "accents")
_ACCENTS = ("kick_glow", "ring_speed", "ring_reach", "ring_opacity", "staff_glow", "sparks")


@dataclass(frozen=True)
class Layer:
    name: str
    kind: str  # image, mist or flyer
    images: list  # premultiplied RGBA; image layers may add a closed variant
    scale: float = 1.0
    origin: tuple = (0, 0)  # this point of the layer, in its own pixels ...
    target: tuple = (0, 0)  # ... sits here on the canvas
    pivot: tuple = (0, 0)  # motions turn and grow about this layer point
    blend: str = "normal"
    opacity: float = 1.0
    motions: list = field(default_factory=list)
    follow: str | None = None
    effects: dict = field(default_factory=dict)
    tint: float = 0.0  # share of the song's hue shift this layer takes


@dataclass(frozen=True)
class Scene:
    canvas: tuple  # (width, height) all placements are written in
    layers: list  # back to front
    titles: np.ndarray  # canvas-sized premultiplied RGBA
    anchors: dict  # name -> (layer name, point in that layer)
    iris_radius: float
    bead: tuple
    spectrum: dict
    accents: dict
    colours: dict | None = None  # see colours.ColourClock
    motif: tuple = ()  # motif names of the drawn band, from the bead outwards
    motif_height: float = 1.0


def load_scene(config_path: Path, layers_dir: Path | None = None) -> Scene:
    config_path = Path(config_path)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for key in _TOP_KEYS:
        if key not in config:
            raise ValueError(f"{config_path.name}: missing key '{key}'")
    for key in _ACCENTS:
        if key not in config["accents"]:
            raise ValueError(f"{config_path.name}: missing key 'accents.{key}'")
    colours = config.get("colours")
    if colours is not None:
        for key in (*STATES, "flash", "hue", "fade", "hue_fade_bars",
                    "release_bars", "flash_bars"):
            if key not in colours:
                raise ValueError(f"{config_path.name}: missing key 'colours.{key}'")
    motif = tuple(config.get("motif", ()))
    if motif and colours is None:
        raise ValueError(f"{config_path.name}: motif needs 'colours'")
    for name in motif:
        if name not in MOTIFS:
            raise ValueError(f"{config_path.name}: unknown motif '{name}'")
    if len(motif) > MOST_MOTIFS:
        raise ValueError(f"{config_path.name}: at most {MOST_MOTIFS} motifs fit")
    folder = Path(layers_dir) if layers_dir else config_path.parent / config["layers_dir"]
    canvas = tuple(config["canvas"])

    cover_path = config_path.parent / config["cover"]
    if not cover_path.is_file():
        raise FileNotFoundError(f"cover image not found: {cover_path.resolve()}")
    with Image.open(cover_path) as source:
        if source.size != canvas:
            raise ValueError(f"cover {cover_path.name} is {source.width}x{source.height}, "
                             f"but the canvas is {canvas[0]}x{canvas[1]}")
        cover = np.asarray(source.convert("RGB"))

    layers = []
    for entry in config["layers"]:
        layers.extend(_layers(entry, folder, cover, config_path.name))

    names = {layer.name for layer in layers}
    for layer in layers:
        if layer.follow and layer.follow not in names:
            raise ValueError(f"layer '{layer.name}' follows unknown layer '{layer.follow}'")
    anchors = {}
    for name, anchor in config["anchors"].items():
        if anchor["layer"] not in names:
            raise ValueError(f"anchor '{name}' is on unknown layer '{anchor['layer']}'")
        anchors[name] = (anchor["layer"], tuple(anchor["at"]))

    return Scene(canvas=canvas, layers=layers,
                 titles=extract_titles(cover, config["titles"]["boxes"]),
                 anchors=anchors, iris_radius=float(config["iris_radius"]),
                 bead=tuple(config["bead"]), spectrum=config["spectrum"],
                 accents=config["accents"], colours=colours,
                 motif=motif, motif_height=float(config.get("motif_height", 1.0)))


def _layers(entry: dict, folder: Path, cover: np.ndarray, config_name: str) -> list:
    """The layer (or, for the symbol group, layers) one JSON entry stands for."""
    name = entry.get("name", "?")

    def need(key: str):
        if key not in entry:
            raise ValueError(f"{config_name}: layer '{name}' missing key '{key}'")
        return entry[key]

    if entry.get("draw") == "symbols":
        scale = float(entry.get("scale", 1.0)) / SUPERSAMPLE
        out = []
        for number, item in enumerate(need("items"), 1):
            try:
                sprite = draw_symbol(item["shape"], item["radius"])
            except ValueError as error:
                raise ValueError(f"{config_name}: layer '{name}': {error}") from None
            half = (sprite.shape[1] // 2, sprite.shape[0] // 2)
            out.append(Layer(f"{name}-{number}", "image", [sprite], origin=half, pivot=half,
                             target=tuple(item["at"]), blend="add", scale=scale,
                             opacity=float(entry.get("opacity", 1.0)),
                             motions=item.get("motions", []), effects={"halo": True}))
        return out

    if entry.get("extract") == "symbols":
        items = need("items")
        out = []
        for number, (item, sprite) in enumerate(zip(items, extract_symbols(cover, items)), 1):
            half = (sprite.shape[1] // 2, sprite.shape[0] // 2)
            out.append(Layer(f"{name}-{number}", "image", [sprite], origin=half, pivot=half,
                             target=tuple(item["at"]), blend="add",
                             scale=float(entry.get("scale", 1.0)),
                             opacity=float(entry.get("opacity", 1.0)),
                             motions=item.get("motions", [])))
        return out

    kind = entry.get("kind", "image")
    if kind == "mist":
        return [Layer(name, "mist", [], blend="screen", opacity=float(need("opacity")),
                      effects={"band": need("band")})]

    path = folder / need("file")
    if not path.is_file() and entry.get("optional"):
        print(f"isteğe bağlı katman yok, atlanıyor: {path.name}")
        return []
    image = load_layer(path, need("key"))
    common = dict(blend=entry.get("blend", "normal"), opacity=float(entry.get("opacity", 1.0)),
                  motions=entry.get("motions", []), follow=entry.get("follow"),
                  tint=float(entry.get("tint", 0.0)))

    if kind == "flyer":
        sprites = split_sprites(image, need("sprites"), path.name, entry.get("heads"))
        centre = (sprites[0].shape[1] // 2, sprites[0].shape[0] // 2)
        return [Layer(name, "flyer", sprites, scale=float(need("scale")), origin=centre,
                      pivot=centre, effects={"path": need("path")}, **common)]

    images = [image]
    if "closed" in entry:
        closed = folder / entry["closed"]["file"]
        if closed.is_file() or not entry["closed"].get("optional"):
            images.append(load_layer(closed, entry["key"]))
        else:
            print(f"isteğe bağlı katman yok, atlanıyor: {closed.name}")
    origin = tuple(need("origin"))
    return [Layer(name, kind, images, scale=float(need("scale")), origin=origin,
                  target=tuple(need("target")), pivot=tuple(entry.get("pivot", origin)),
                  effects=entry.get("effects", {}), **common)]
