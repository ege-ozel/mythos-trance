"""Turn delivered art into premultiplied RGBA layers; lift symbols and titles from the cover."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

from visualizer.looks import recolour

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


def load_looks(path: Path, looks: dict) -> list[np.ndarray]:
    """One premultiplied layer for each look of a painting of light on black."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"layer image not found: {path.resolve()}")
    with Image.open(path) as source:
        rgb = np.asarray(source.convert("RGB"))
    if looks.get("solid"):
        # Metal that stays opaque however dark its engraving: the alpha comes from where the
        # original has light at all, not from how bright the new colour is.
        lum = rgb.max(axis=2).astype(np.float32) / 255.0
        share = np.clip((lum - 0.06) / 0.16, 0.0, 1.0)
        share = share * share * (3.0 - 2.0 * share)
        return [_pack(recolour(rgb, look, looks).astype(np.float32) * share[..., None],
                      share * 255.0) for look in looks["variants"]]
    return [_key_black(recolour(rgb, look, looks).astype(np.float32), path.name)
            for look in looks["variants"]]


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
    # Remove only the screen that is really there, then fade with the matte. Taking the
    # choked matte's share instead would strip all green from thin lines and turn grey
    # twigs pink.
    colour = np.clip(rgb - (1.0 - painted)[..., None] * background, 0, 255)
    colour *= (alpha / np.maximum(painted, 1e-3))[..., None]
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


def inbetweens(poses: list[np.ndarray], count: int) -> list[np.ndarray]:
    """The premultiplied `poses` with `count` more drawn between each neighbouring two.

    Each is found by following the picture's motion from one pose to the next
    (optical flow) and blending the two poses moved to that moment, so a wing
    travels instead of fading out over its next position.
    """
    out = [poses[0]]
    for before, after in zip(poses, poses[1:]):
        a, b = before.astype(np.float32), after.astype(np.float32)
        forward, back = _motion(a, b), _motion(b, a)
        for number in range(1, count + 1):
            part = number / (count + 1)
            mixed = (1 - part) * _carried(a, forward, part) + part * _carried(b, back, 1 - part)
            out.append(np.clip(np.round(mixed), 0, 255).astype(np.uint8))
        out.append(after)
    return out


def _motion(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(H, W, 2): where each pixel of `a` has moved to in `b`."""
    def grey(pose):  # the outline matters as much as the colour
        return np.clip(0.5 * pose[..., :3].mean(axis=2) + 0.5 * pose[..., 3], 0, 255).astype(np.uint8)

    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return flow.calc(grey(a), grey(b), None)


def _carried(pose: np.ndarray, motion: np.ndarray, part: float) -> np.ndarray:
    """`pose` moved `part` of the way along `motion`."""
    height, width = pose.shape[:2]
    x, y = np.meshgrid(np.arange(width, dtype=np.float32), np.arange(height, dtype=np.float32))
    return cv2.remap(pose, x - part * motion[..., 0], y - part * motion[..., 1],
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def split_islands(rgba: np.ndarray, solid: int,
                  smallest: int) -> list[tuple[np.ndarray, tuple[int, int]]]:
    """(sprite, its top left in the layer) for each separate shape, left to right.

    A shape is at least `smallest` pixels more opaque than `solid`; fainter
    pixels and specks go with the nearest one. Shapes that touch stay together.
    """
    labels, _ = ndimage.label(rgba[..., 3] > solid, structure=np.ones((3, 3)))
    bodies = np.flatnonzero(np.bincount(labels.ravel())[1:] >= smallest) + 1
    if not len(bodies):
        raise ValueError("no island found in the layer")
    labels[~np.isin(labels, bodies)] = 0
    rows, columns = ndimage.distance_transform_edt(labels == 0, return_distances=False,
                                                   return_indices=True)
    owner = np.where(rgba.any(axis=2), labels[rows, columns], 0)
    out = []
    for body in bodies:
        ys, xs = np.nonzero(owner == body)
        top, left = ys.min(), xs.min()
        window = slice(top, ys.max() + 1), slice(left, xs.max() + 1)
        sprite = np.where((owner[window] == body)[..., None], rgba[window], 0).astype(np.uint8)
        out.append((sprite, (int(left), int(top))))
    return sorted(out, key=lambda island: island[1])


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


def clear_mask(shape: tuple, boxes: list) -> np.ndarray:
    """0 inside the title boxes' {"clear": [x0, y0, x1, y1]} holes, 1 elsewhere."""
    keep = np.ones(shape, np.float32)
    for region in boxes:
        if isinstance(region, dict) and "clear" in region:
            x0, y0, x1, y1 = region["clear"]
            keep[y0:y1, x0:x1] = 0.0
    return keep


def add_shadow(titles: np.ndarray, strength: float, keep: np.ndarray | None = None) -> np.ndarray:
    """The lettering with a soft dark rim, so that it reads on a bright painting."""
    if strength <= 0:
        return titles
    alpha = titles[..., 3].astype(np.float32) / 255
    spread = cv2.GaussianBlur(cv2.dilate(alpha, np.ones((29, 29))), (0, 0), 17)
    if keep is not None:  # no shadow over a cleared light, fading in around it
        spread *= cv2.GaussianBlur(cv2.erode(keep, np.ones((15, 15))), (0, 0), 8)
    shaded = alpha + strength * spread * (1 - alpha)
    return np.dstack([titles[..., :3], np.round(shaded * 255).astype(np.uint8)])


def extract_titles(cover: np.ndarray, boxes: list) -> np.ndarray:
    """The lettering and ornaments inside `boxes`, solid where they are bright.

    A region is a box [x0, y0, x1, y1], a disc {"circle": [x, y, radius]} or
    {"box": [...], "halo": pixels}: a box that also keeps, exactly as painted, everything
    within `halo` pixels of the lettering, so its dark bevelled edges stay whole.
    A disc or a halo box may carry "gain" to brighten what it keeps; a halo box may also
    carry "glow", a soft light of its own colour around the lettering.
    {"clear": [x0, y0, x1, y1]} takes a soft-edged hole out of the lifted picture, for
    a light of the painting that reaches into a box and would be cut at the box's edge.
    {"letter": [x0, y0, x1, y1]} takes all of a thin letter the box's own threshold breaks
    into specks: every stroke brighter than the sky, with its small gaps closed.
    """
    luminance = cover.astype(np.float32) @ _LUMA / 255.0
    alpha = np.zeros(luminance.shape, np.float32)
    lift = np.ones(luminance.shape, np.float32)
    glows = []
    for region in boxes:
        if isinstance(region, dict) and "clear" in region:
            continue
        if isinstance(region, dict) and "letter" in region:
            x0, y0, x1, y1 = region["letter"]
            strokes = (luminance[y0:y1, x0:x1] > 0.18).astype(np.uint8)
            strokes = cv2.morphologyEx(np.pad(strokes, 4), cv2.MORPH_CLOSE, np.ones((5, 5)))[4:-4, 4:-4]
            soft = cv2.GaussianBlur(cv2.dilate(strokes, np.ones((3, 3))).astype(np.float32), (0, 0), 1)
            alpha[y0:y1, x0:x1] = np.maximum(alpha[y0:y1, x0:x1], soft)
            continue
        disc, halo = None, 0
        if isinstance(region, dict) and "box" in region:
            x0, y0, x1, y1 = region["box"]
            halo = int(region.get("halo", 0))
            if region.get("glow"):
                glows.append((x0, y0, x1, y1, float(region["glow"])))
            lift[y0:y1, x0:x1] = float(region.get("gain", 1.0))
        elif isinstance(region, dict):
            x, y, radius = region["circle"]
            x0, y0, x1, y1 = x - radius, y - radius, x + radius + 1, y + radius + 1
            rows, columns = np.mgrid[y0:y1, x0:x1]
            disc = np.hypot(columns - x, rows - y) <= radius
            lift[y0:y1, x0:x1][disc] = float(region.get("gain", 1.0))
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
        if halo:  # soft at its outer edge, so no hard rim of the cover's sky shows
            ring = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
                                                              (2 * halo + 1, 2 * halo + 1)))
            fade = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), halo / 3)
            core = np.maximum(core, np.clip(2 * fade, 0, 1))  # solid inside, fading just outside
        alpha[y0:y1, x0:x1] = np.maximum(alpha[y0:y1, x0:x1],
                                         np.maximum(core, part * grown))
    alpha = alpha * cv2.GaussianBlur(clear_mask(luminance.shape, boxes), (0, 0), 2)
    painted = np.minimum(cover.astype(np.float32) * lift[..., None], 255.0)
    shown = painted * alpha[..., None]
    for x0, y0, x1, y1, strength in glows:
        letters = np.zeros_like(shown)  # only the bright strokes give light
        bright = np.clip((luminance[y0:y1, x0:x1] - 0.35) / 0.35, 0, 1)
        letters[y0:y1, x0:x1] = shown[y0:y1, x0:x1] * bright[..., None]
        light = cv2.GaussianBlur(letters, (0, 0), 5) + cv2.GaussianBlur(letters, (0, 0), 14)
        shown = np.minimum(shown + strength * light * (1 - alpha[..., None]), 255.0)
    return _pack(shown, alpha * 255.0)
