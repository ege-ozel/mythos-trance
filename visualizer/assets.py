"""Turn delivered art into premultiplied RGBA layers; lift symbols and titles from the cover."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

_LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def load_layer(path: Path, key: str) -> np.ndarray:
    """(H, W, 4) uint8, premultiplied. `key` says how the background was painted."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"layer image not found: {path.resolve()}")
    with Image.open(path) as source:
        if "A" in source.getbands() or "transparency" in source.info:
            rgba = np.asarray(source.convert("RGBA")).astype(np.float32)
            if (rgba[..., 3] < 10).mean() > 0.01:
                return _pack(rgba[..., :3] * rgba[..., 3:] / 255.0, rgba[..., 3])
        rgb = np.asarray(source.convert("RGB")).astype(np.float32)
    if key == "green":
        return _key_green(rgb, path.name)
    if key == "black":
        return _key_black(rgb, path.name)
    if key == "opaque":
        return _pack(rgb, np.full(rgb.shape[:2], 255.0))
    raise ValueError(f"{path.name}: unknown key '{key}'")


def _pack(colour: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    alpha = np.clip(np.round(alpha), 0, 255)
    colour = np.minimum(np.clip(np.round(colour), 0, 255), alpha[..., None])
    return np.dstack([colour, alpha]).astype(np.uint8)


def _key_green(rgb: np.ndarray, name: str) -> np.ndarray:
    excess = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
    screen = excess > 150
    if screen.mean() < 0.05:
        raise ValueError(f"{name}: no green background found (expected flat #00FF00)")
    background = np.median(rgb[screen], axis=0)
    alpha = np.clip(1.0 - excess / np.median(excess[screen]), 0.0, 1.0).astype(np.float32)
    alpha[alpha < 0.06] = 0.0
    alpha[alpha > 0.94] = 1.0
    # Gold and warm stone carry green of their own: the treatment below made for blue
    # and violet art would turn their edges pink.
    solid = alpha > 0.5
    warm = bool(solid.any()) and rgb[solid][:, 0].mean() > 1.2 * rgb[solid][:, 2].mean()
    painted = alpha
    # Pull the matte in by a hair so no screen-coloured rim survives.
    choked = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3))), (3, 3), 0)
    alpha = np.minimum(alpha, choked)
    # What is left after removing the screen's share is the premultiplied colour.
    if warm:  # remove only the screen that is really there, then fade with the matte
        colour = np.clip(rgb - (1.0 - painted)[..., None] * background, 0, 255)
        colour *= (alpha / np.maximum(painted, 1e-3))[..., None]
    else:
        colour = np.clip(rgb - (1.0 - alpha)[..., None] * background, 0, 255)
    red, green, blue = colour[..., 0], colour[..., 1], colour[..., 2]
    near_edge = cv2.erode(alpha, np.ones((5, 5))) < 0.99
    strongest = np.maximum(red, blue)
    edge_cap = 0.8 * strongest if warm else 0.45 * (red + blue)
    inner_cap = 0.92 * strongest if warm else strongest
    colour[..., 1] = np.where(near_edge, np.minimum(green, edge_cap),
                              np.minimum(green, inner_cap))
    # Along the rim the painted colour is unreliable, so borrow it from just inside.
    inside = (cv2.erode(alpha, np.ones((5, 5))) >= 0.99).astype(np.float32)
    weight = cv2.boxFilter(inside, -1, (9, 9), normalize=True)
    borrowed = cv2.boxFilter(colour * inside[..., None], -1, (9, 9), normalize=True)
    rim = (inside == 0) & (alpha > 0) & (weight > 0.003)
    colour[rim] = (borrowed[rim] / weight[rim][:, None]) * alpha[rim][:, None]
    return _pack(colour, alpha * 255.0)


def _key_black(rgb: np.ndarray, name: str) -> np.ndarray:
    if (rgb.max(axis=2) < 24).mean() < 0.25:
        raise ValueError(f"{name}: background is not black (expected flat #000000)")
    light = np.clip((rgb - 8.0) * 255.0 / 247.0, 0, 255)
    return _pack(light, light.max(axis=2))


def split_sprites(rgba: np.ndarray, count: int, name: str, anchors=None) -> list[np.ndarray]:
    """Cut a one-row sprite sheet into equal canvases.

    With `anchors` (one sheet point per sprite, such as the head) each canvas is
    centred on that point, so the poses do not jump when they are cycled.
    """
    width = rgba.shape[1]
    columns = np.nonzero((rgba[..., 3] > 128).any(axis=0))[0]
    groups = np.split(columns, np.nonzero(np.diff(columns) > 8)[0] + 1) if len(columns) else []
    groups = [g for g in groups if len(g) > max(width // 100, 1)]
    if len(groups) != count:
        raise ValueError(f"expected {count} sprites, found {len(groups)} in {name}")

    cuts = [0] + [(a[-1] + b[0] + 1) // 2 for a, b in zip(groups, groups[1:])] + [width]
    parts = []
    for i, (left, right) in enumerate(zip(cuts, cuts[1:])):
        slab = rgba[:, left:right]
        rows, cols = np.nonzero(slab[..., 3])
        part = slab[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
        if anchors is None:
            centre = (part.shape[1] // 2, part.shape[0] // 2)
        else:
            centre = (anchors[i][0] - left - cols.min(), anchors[i][1] - rows.min())
        parts.append((part, centre))

    half_w = max(max(cx, p.shape[1] - cx) for p, (cx, _) in parts)
    half_h = max(max(cy, p.shape[0] - cy) for p, (_, cy) in parts)
    out = []
    for part, (cx, cy) in parts:
        canvas = np.zeros((2 * half_h, 2 * half_w, 4), np.uint8)
        x, y = half_w - cx, half_h - cy
        canvas[y:y + part.shape[0], x:x + part.shape[1]] = part
        out.append(canvas)
    return out


def extract_symbols(cover: np.ndarray, symbols: list[dict]) -> list[np.ndarray]:
    """Lift thin whitish symbols off the cover as sprites of pure added light."""
    ellipse = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    tophat = cv2.morphologyEx(cover.min(axis=2), cv2.MORPH_TOPHAT, ellipse)
    disc = np.zeros(cover.shape[:2], np.uint8)
    for symbol in symbols:
        cv2.circle(disc, tuple(symbol["at"]), symbol["radius"], 255, -1)
    lines = ((tophat > 0.045 * 255) & (disc > 0)).astype(np.uint8) * 255
    lines = cv2.dilate(lines, np.ones((3, 3), np.uint8))
    cleaned = cv2.inpaint(np.ascontiguousarray(cover), lines, 4, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(lines.astype(np.float32) / 255.0, (3, 3), 0)
    light = np.clip(cover.astype(np.float32) - cleaned, 0, 255)
    light *= np.clip(soft * 1.5, 0, 1)[..., None]

    sprites = []
    for symbol in symbols:
        (x, y), radius = symbol["at"], symbol["radius"]
        half = radius + 4
        padded = np.pad(light, ((half, half), (half, half), (0, 0)))
        patch = padded[y:y + 2 * half, x:x + 2 * half].copy()
        rows, cols = np.mgrid[0:2 * half, 0:2 * half] + 0.5 - half
        patch[np.hypot(cols, rows) > radius + 1] = 0
        sprites.append(_pack(patch, patch.max(axis=2)))
    return sprites


def extract_titles(cover: np.ndarray, boxes: list) -> np.ndarray:
    """The lettering and ornaments inside `boxes`, solid where they are bright.

    A region is a box [x0, y0, x1, y1] or a disc {"circle": [x, y, radius]}.
    """
    luminance = cover.astype(np.float32) @ _LUMA / 255.0
    alpha = np.zeros(luminance.shape, np.float32)
    for region in boxes:
        disc = None
        if isinstance(region, dict):
            x, y, radius = region["circle"]
            x0, y0, x1, y1 = x - radius, y - radius, x + radius + 1, y + radius + 1
            rows, columns = np.mgrid[y0:y1, x0:x1]
            disc = np.hypot(columns - x, rows - y) <= radius
        else:
            x0, y0, x1, y1 = region
        part = np.clip((luminance[y0:y1, x0:x1] - 0.18) / 0.30, 0, 1)
        if disc is not None:
            part = part * disc
        count, labels, stats, _ = cv2.connectedComponentsWithStats((part > 0.5).astype(np.uint8))
        large = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 40]
        core = np.isin(labels, large).astype(np.uint8)
        core = cv2.morphologyEx(np.pad(core, 4), cv2.MORPH_CLOSE, np.ones((5, 5)))[4:-4, 4:-4]
        grown = cv2.dilate(core, np.ones((7, 7))) > 0
        alpha[y0:y1, x0:x1] = np.maximum(alpha[y0:y1, x0:x1],
                                         np.maximum(core, part * grown))
    return _pack(cover.astype(np.float32) * alpha[..., None], alpha * 255.0)
