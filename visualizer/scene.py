"""Turn a per-god JSON file into the image, masks and points the engine draws with."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

NEBULA, SKY, FOG, LOCK = 0, 1, 2, 3

_FEATHER_RADIUS = 9  # Gaussian sigma in output pixels, about a 24 px soft edge
_LOCK_DILATE = 3
_LOCK_FEATHER_RADIUS = 1
_EFFECTS = ("flow_px", "bass_flow_px", "bass_glow", "star_twinkle", "eye_breath",
            "breath_period", "fog_opacity", "kick_glow", "ring_speed", "ring_reach",
            "ring_opacity", "staff_glow")


@dataclass(frozen=True)
class Scene:
    image: np.ndarray  # (H, W, 3) uint8
    masks: np.ndarray  # (H, W, 4) uint8, indexed by NEBULA, SKY, FOG, LOCK
    eye: tuple[float, float]
    iris_radius: float
    staff: tuple[float, float]
    bead: tuple[float, float]
    spectrum: dict
    effects: dict


def load_scene(config_path: Path, image_path: Path | None = None,
               size: tuple[int, int] = (1920, 1080)) -> Scene:
    config_path = Path(config_path)
    config = json.loads(config_path.read_text(encoding="utf-8"))

    def get(key: str):
        node = config
        for part in key.split("."):
            if not isinstance(node, dict) or part not in node:
                raise ValueError(f"{config_path}: missing key '{key}'")
            node = node[part]
        return node

    source_width, source_height = get("source_size")
    if image_path is None:
        image_path = config_path.parent / get("image")
    image_path = Path(image_path)
    if not image_path.is_file():
        raise FileNotFoundError(f"scene image not found: {image_path.resolve()}")
    with Image.open(image_path) as source:
        if source.size != (source_width, source_height):
            raise ValueError(
                f"image {image_path} is {source.width}x{source.height}, but "
                f"{config_path.name} expects {source_width}x{source_height}")
        resized = source.convert("RGB").resize(size, Image.LANCZOS)
    image = np.asarray(resized, dtype=np.uint8)

    sx, sy = size[0] / source_width, size[1] / source_height

    def point(key: str) -> tuple[float, float]:
        x, y = get(key)
        return x * sx, y * sy

    def scaled(points) -> list[tuple[float, float]]:
        return [(x * sx, y * sy) for x, y in points]

    def region(draw_shape) -> np.ndarray:
        canvas = Image.new("L", size, 0)
        draw_shape(ImageDraw.Draw(canvas))
        return _soft(canvas, _FEATHER_RADIUS)

    def polygon(points) -> np.ndarray:
        return region(lambda d: d.polygon(scaled(points), fill=255))

    def keep(draw_shape) -> np.ndarray:
        """A protected shape: full strength inside, soft edge only outwards."""
        canvas = Image.new("L", size, 0)
        draw_shape(ImageDraw.Draw(canvas))
        return np.clip(2.0 * _soft(canvas, _FEATHER_RADIUS), 0.0, 1.0)

    boxes = [(x0 * sx, y0 * sy, x1 * sx, y1 * sy)
             for x0, y0, x1, y1 in get("masks.title_boxes")]
    (cx, cy), (rx, ry) = get("masks.keep_eye.center"), get("masks.keep_eye.radius")
    ellipse = ((cx - rx) * sx, (cy - ry) * sy, (cx + rx) * sx, (cy + ry) * sy)

    titles = keep(lambda d: [d.rectangle(box, fill=255) for box in boxes])
    eye_area = keep(lambda d: d.ellipse(ellipse, fill=255))
    figure = keep(lambda d: d.polygon(scaled(get("masks.keep_figure")), fill=255))
    nebula = np.maximum.reduce([polygon(p) for p in get("masks.nebula")])

    masks = np.zeros((size[1], size[0], 4), dtype=np.uint8)
    for channel, values in (
        (NEBULA, nebula * (1 - eye_area) * (1 - figure) * (1 - titles)),
        (SKY, polygon(get("masks.sky")) * (1 - titles)),
        (FOG, polygon(get("masks.fog")) * (1 - figure)),
    ):
        masks[:, :, channel] = np.round(values * 255)
    masks[:, :, LOCK] = _lock(image, boxes, get("masks.title_threshold"))

    spectrum = {"inner": get("spectrum.inner") * sx, "outer": get("spectrum.outer") * sx,
                "half_height": get("spectrum.half_height") * sy}
    return Scene(
        image=image, masks=masks,
        eye=point("points.eye"), iris_radius=get("points.iris_radius") * sx,
        staff=point("points.staff"), bead=point("points.bead"),
        spectrum=spectrum,
        effects={name: float(get(f"effects.{name}")) for name in _EFFECTS},
    )


def _soft(canvas: Image.Image, radius: float) -> np.ndarray:
    blurred = canvas.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(blurred, dtype=np.float32) / 255.0


def _lock(image: np.ndarray, boxes, threshold: float) -> np.ndarray:
    """Bright pixels inside the title boxes: the letters that must never change."""
    luminance = image.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255.0
    inside = Image.new("L", (image.shape[1], image.shape[0]), 0)
    draw = ImageDraw.Draw(inside)
    for box in boxes:
        draw.rectangle(box, fill=255)
    letters = (luminance >= threshold) & (np.asarray(inside) > 0)
    core = Image.fromarray(letters.astype(np.uint8) * 255).filter(
        ImageFilter.MaxFilter(2 * _LOCK_DILATE + 1))
    soft = core.filter(ImageFilter.GaussianBlur(_LOCK_FEATHER_RADIUS))
    return np.maximum(np.asarray(core), np.asarray(soft))
