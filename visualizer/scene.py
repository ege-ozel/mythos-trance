"""A scene is a stack of layers described in JSON, plus titles and accent anchors."""
import json
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from visualizer.assets import add_shadow, clear_mask, extract_symbols, extract_titles, load_layer,\
    inbetweens, load_looks, split_islands, split_sprites
from visualizer.colours import STATES
from visualizer.motif import MOST_MOTIFS, MOTIFS
from visualizer.solids import SOLIDS, Solid
from visualizer.symbols import SUPERSAMPLE, draw_symbol, ring_path

_TOP_KEYS = ("canvas", "layers_dir", "cover", "layers", "titles", "anchors", "iris_radius",
             "bead", "spectrum", "accents")
_LOOKS = ("every_bars", "glide_bars", "dip", "rest", "variants")
_LOOK = ("gamma", "strength", "fade")
_MORPH = ("file", "every_bars", "hold_bars", "glide_bars")
_ISLANDS = ("solid", "smallest", "rock", "bob", "swivel")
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
    looks: dict | None = None  # its images are looks that follow the song, see looks.py
    shield: bool = False  # the drawn band leaves this painting untouched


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
    title_shadow: float = 0.0  # how dark the soft shadow around the titles is, 0..1
    title_keep: np.ndarray | None = None  # (H, W) 0..1: where that shadow may fall
    band_mask: np.ndarray | None = None  # (H, W) uint8: where the band must not draw
    bead_radius: float | None = None  # radius of the bead's circle in the titles, if any
    camera: dict | None = None  # 2.5D drift: centre, sway (px), dolly, period; layers give "depth"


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

    titles = extract_titles(cover, config["titles"]["boxes"])
    circles = [box["circle"][2] for box in config["titles"]["boxes"]
               if isinstance(box, dict) and "circle" in box]
    return Scene(canvas=canvas, layers=layers, titles=titles, band_mask=_band_mask(titles, layers),
                 bead_radius=float(circles[0]) if circles else None, camera=config.get("camera"),
                 anchors=anchors, iris_radius=float(config["iris_radius"]),
                 bead=tuple(config["bead"]), spectrum=config["spectrum"],
                 accents=config["accents"], colours=colours,
                 motif=motif, motif_height=float(config.get("motif_height", 1.0)),
                 title_shadow=float(config["titles"].get("shadow", 0.0)),
                 title_keep=clear_mask(titles.shape[:2], config["titles"]["boxes"]))


def _erased(image: np.ndarray, boxes) -> np.ndarray:
    """`image` with these [x0, y0, x1, y1] boxes, in its own pixels, made clear."""
    for x0, y0, x1, y1 in boxes:
        image[max(y0, 0):y1, max(x0, 0):x1] = 0
    return image


def _band_mask(titles: np.ndarray, layers: list) -> np.ndarray:
    """Where the band must not draw: the titles and every shield layer, at rest."""
    height, width = titles.shape[:2]
    mask = titles[..., 3].copy()
    for layer in layers:
        if not layer.shield or not layer.images:
            continue
        s = layer.scale
        move = np.float32([[s, 0, layer.target[0] - s * layer.origin[0]],
                           [0, s, layer.target[1] - s * layer.origin[1]]])
        alpha = cv2.warpAffine(layer.images[0][..., 3], move, (width, height),
                               flags=cv2.INTER_LINEAR, borderValue=0)
        mask = np.maximum(mask, alpha)
    return mask


def _dimmed(entry: dict) -> dict:
    """A symbol layer's steady brightness ("gain"), as the loudness effect at one level."""
    if "gain" not in entry:
        return {}
    gain = float(entry["gain"])
    return {"loudness": {"gain": [[0.0, gain], [1.0, gain]]}}


def _moment(entry: dict, number: int) -> dict:
    """What one symbol does at the scene's special moments. The medallion nearest each "spot"
    swells on the way there; the others only fade out."""
    events, taken = entry["events"], {}
    for spot in events["spots"]:
        free = [n for n, item in enumerate(entry["items"], 1)
                if len(item["shape"]) > 1 and n not in taken]
        taken[min(free, key=lambda n: np.hypot(*np.subtract(entry["items"][n - 1]["at"], spot)))] = spot
    size = events["radius"] / (entry["items"][number - 1]["radius"] * float(entry.get("scale", 1.0)) * 1.1)
    return {"parts": events["parts"], "number": number, "spot": taken.get(number), "size": size}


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
        if "path" in entry.get("ring", {}):  # the ring itself, as two halves
            ring = entry["ring"]
            for near in (False, True):
                sprite = ring_path(ring["radius"], ring["depth"], near)
                half = (sprite.shape[1] // 2, sprite.shape[0] // 2)
                out.append(Layer(f"{name}-path-{'near' if near else 'far'}", "image", [sprite],
                                 origin=half, pivot=half, target=tuple(ring["centre"]), blend="add",
                                 scale=0.5, motions=[],
                                 effects={"halo": True, "palette": ring["path"], "half": ring["round"],
                                          "near": near, "depth": ring.get("camera", 0.0)}))
        for number, item in enumerate(need("items"), 1):
            try:
                sprite = draw_symbol(item["shape"], item["radius"], entry.get("style") == "fine")
            except ValueError as error:
                raise ValueError(f"{config_name}: layer '{name}': {error}") from None
            half = (sprite.shape[1] // 2, sprite.shape[0] // 2)
            effects = {"halo": True}
            if "fades" in entry:  # each symbol a little after the one before
                fades = dict(entry["fades"])
                fades["offset_bars"] = (number - 1) * fades.pop("stagger_bars", 0)
                effects["fades"] = fades
            if "travel" in item:  # leaves its place for a point on another layer
                effects["travel"] = item["travel"]
            effects.update(_dimmed(entry))
            if "palette" in entry:  # [centre, rim] colours, one pair after another round the symbols
                effects["palette"] = entry["palette"][(number - 1) % len(entry["palette"])]
            if "depth" in entry:  # its own place in depth, spread evenly and never in order
                near = (number * 0.618034) % 1.0
                effects["depth"] = 0.2 + 0.7 * near
                effects["float"] = {"near": near, "seed": (number * 0.381966) % 1.0, **entry["depth"]}
                if "camera" in entry["depth"]:  # one plane for the camera, so none slides into another
                    effects["depth"] = entry["depth"]["camera"]
            if "solid" in entry:  # a line object in space, its form changing as it turns
                solid = Solid(item["shape"], item["radius"], SOLIDS[(number - 1) % len(SOLIDS)],
                              entry["solid"]["period"], (number * 0.618034) % 1.0)
                effects["solid"] = solid
                sprite = solid.draw(0.0)
                effects["backing"] = entry["solid"].get("backing", 0.0)
            if "ring" in entry:  # evenly round one tilted ring in depth, in place of its own spot
                count = len(entry["items"])  # in steps of five, so like kinds do not bunch
                effects["ring"] = {**entry["ring"], "at": ((number - 1) * 5 % count) / count}
                effects["depth"] = entry["ring"].get("camera", 0.0)
            if "events" in entry:  # special moments: a few swell and glow, all go, all come back
                effects["events"] = _moment(entry, number)
            out.append(Layer(f"{name}-{number}", "image", [sprite], origin=half, pivot=half,
                             target=tuple(item["at"]), blend="backed" if effects.get("backing") else "add",
                             scale=scale,
                             opacity=float(entry.get("opacity", 1.0)),
                             motions=item.get("motions", []), effects=effects))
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
                             motions=item.get("motions", []), effects=_dimmed(entry)))
        return out

    kind = entry.get("kind", "image")
    if kind == "mist":
        return [Layer(name, "mist", [], blend="screen", opacity=float(need("opacity")),
                      effects={"band": need("band")})]

    path = folder / need("file")
    if not path.is_file() and entry.get("optional"):
        print(f"isteğe bağlı katman yok, atlanıyor: {path.name}")
        return []
    looks = entry.get("looks")
    if looks is not None and "files" in looks:
        # Paintings that take turns (the beard in the wind): same size, any key.
        for key in _LOOKS[:-1]:
            if key not in looks:
                raise ValueError(f"{config_name}: layer '{name}' missing key 'looks.{key}'")
    if looks is None or "files" in looks:
        image = add_shadow(_erased(load_layer(path, need("key")), entry.get("erase", ())),
                           float(entry.get("shadow", 0.0)))
    else:
        if kind != "image" or need("key") != "black" or "closed" in entry:
            raise ValueError(f"{config_name}: layer '{name}': looks need a plain image "
                             f"layer of light on black")
        for key in _LOOKS:
            if key not in looks:
                raise ValueError(f"{config_name}: layer '{name}' missing key 'looks.{key}'")
        if not looks["variants"] or any(key not in look for look in looks["variants"]
                                        for key in _LOOK):
            raise ValueError(f"{config_name}: layer '{name}': every one of looks.variants "
                             f"needs {', '.join(_LOOK)}")
    common = dict(blend=entry.get("blend", "normal"), opacity=float(entry.get("opacity", 1.0)),
                  motions=entry.get("motions", []), follow=entry.get("follow"),
                  tint=float(entry.get("tint", 0.0)), shield=bool(entry.get("shield", False)))

    if kind == "flyer":
        sprites = split_sprites(image, need("sprites"), path.name, entry.get("heads"))
        sprites = inbetweens(sprites[:entry.get("poses", len(sprites))], entry.get("inbetween", 0))
        centre = (sprites[0].shape[1] // 2, sprites[0].shape[0] // 2)
        return [Layer(name, "flyer", sprites, scale=float(need("scale")), origin=centre,
                      pivot=centre, effects={"path": need("path")}, **common)]

    if "islands" in entry:
        if kind != "image" or looks or "closed" in entry:
            raise ValueError(f"{config_name}: layer '{name}': islands need a plain image layer")
        for key in _ISLANDS:
            if key not in entry["islands"]:
                raise ValueError(f"{config_name}: layer '{name}' missing key 'islands.{key}'")
        return _islands(name, image, entry["islands"], float(need("scale")),
                        tuple(need("origin")), tuple(need("target")),
                        dict(common, effects=entry.get("effects", {})))

    if looks and "files" in looks:
        images = [image] + [load_layer(folder / name_, need("key")) for name_ in looks["files"]]
        if any(other.shape != image.shape for other in images[1:]):
            raise ValueError(f"{config_name}: layer '{name}': looks.files must be as large as "
                             f"{entry['file']}")
        looks = {key: value for key, value in looks.items() if key != "files"}
        looks["variants"] = [{} for _ in images]
    else:
        images = [_erased(look, entry.get("erase", ())) for look in load_looks(path, looks)]             if looks else [image]
    if "morph" in entry:
        morph = entry["morph"]
        if kind != "image" or looks or "closed" in entry:
            raise ValueError(f"{config_name}: layer '{name}': morph needs a plain image layer")
        for key in _MORPH:
            if key not in morph:
                raise ValueError(f"{config_name}: layer '{name}' missing key 'morph.{key}'")
        images.append(load_layer(folder / morph["file"], need("key")))
        if images[1].shape != image.shape:
            raise ValueError(f"{config_name}: layer '{name}': {morph['file']} must be as "
                             f"large as {entry['file']}")
        looks = {key: value for key, value in morph.items() if key != "file"}
    if "closed" in entry:
        closed = folder / entry["closed"]["file"]
        if closed.is_file() or not entry["closed"].get("optional"):
            images.append(load_layer(closed, entry["key"]))
        else:
            print(f"isteğe bağlı katman yok, atlanıyor: {closed.name}")
    effects = entry.get("effects", {})
    for planet in effects.get("planets", ()):
        if "surface" in planet:  # a flat map of the whole globe, wrapped round it
            planet["surface_pixels"] = load_layer(folder / planet["surface"], "opaque")
    origin = tuple(need("origin"))
    return [Layer(name, kind, images, scale=float(need("scale")), origin=origin,
                  target=tuple(need("target")), pivot=tuple(entry.get("pivot", origin)),
                  effects=effects, looks=looks, **common)]


def _islands(name: str, image: np.ndarray, config: dict, scale: float, origin: tuple,
             target: tuple, common: dict) -> list:
    """A layer per island, each rocking, bobbing and swivelling about its own middle."""
    bodies = split_islands(image, config["solid"], config["smallest"])
    out = []
    for number, (sprite, (left, top)) in enumerate(bodies):
        half = (sprite.shape[1] / 2, sprite.shape[0] / 2)
        place = tuple(target[axis] + scale * ((left, top)[axis] + half[axis] - origin[axis])
                      for axis in (0, 1))
        # Golden-ratio steps, so that no two islands keep time with each other.
        pace = 0.85 + 0.3 * ((number * 0.618) % 1.0)
        phase = (number * 0.381) % 1.0
        rock, bob, swivel = config["rock"], config["bob"], config["swivel"]
        own = [{"kind": "sway", "degrees": rock["degrees"] * (-1) ** number,
                "period": rock["period"] * pace, "phase": phase},
               {"kind": "drift", "y": bob["y"], "period": bob["period"] * pace,
                "phase": (phase + 0.5) % 1.0},
               {"kind": "swivel", "amount": swivel["amount"], "period": swivel["period"] * pace,
                "phase": (phase + 0.25) % 1.0}]
        out.append(Layer(f"{name}-{number + 1}", "image", [sprite], scale=scale, origin=half,
                         pivot=half, target=place,
                         **dict(common, motions=[*common["motions"], *own])))
    return out
