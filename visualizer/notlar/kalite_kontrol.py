"""Quick QC of a visualizer scene: the routine measurements a reviewer would otherwise do by hand.

Usage (from the repo root):
    python visualizer/notlar/kalite_kontrol.py visualizer/scenes/dionysos.json [--still still.png]

Reports, per layer: registration against the cover at rest, see-through (semi-transparent) objects,
bottom-strip gaps, edge exposure under drift/breathe, missing music reaction, unused files, looks that
should stay in sync, opacity keys, layers that are lit from the first frame, and (with --still)
brightness and blown-highlight share of a rendered frame. Prints findings; changes nothing.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from visualizer.assets import load_layer  # noqa: E402

REACT = {"loudness", "burst", "hue", "bass_glow", "twinkle"}
OPEN = {"warm", "appear", "unveil", "fades"}


def rest_place(layer, size):
    """Affine (2x3) taking layer pixels to canvas pixels at rest."""
    s = layer.get("scale", 1.0)
    ox, oy = layer.get("origin", (size[0] / 2, size[1] / 2))
    tx, ty = layer.get("target", (ox, oy))
    return np.array([[s, 0, tx - s * ox], [0, s, ty - s * oy]], np.float32)


def motion_reach(layer):
    dx = sum(m.get("x", 0) for m in layer.get("motions", []) if m["kind"] == "drift")
    dy = sum(m.get("y", 0) for m in layer.get("motions", []) if m["kind"] == "drift")
    br = sum(m.get("amount", 0) for m in layer.get("motions", []) if m["kind"] == "breathe")
    return dx, dy, br


GREEK = {"zeus", "poseidon", "hera", "athena", "dionysos", "hades", "apollon", "artemis", "ares",
         "aphrodite", "hermes", "hephaistos", "demeter"}
# The layer that is the god's body (its followers count as the figure too).
FIGURE = {"tengri": "saman", "erlik": "taht", "kayra-han": "taht", "ulgen": "taht", "ay-ata": "taht",
          "yel-ana": "yelana"}
BREATHE_MIN_PERIOD, BREATHE_MAX_AMOUNT = 10.0, 0.006  # user rule, 2026-12-09 (figure, titles, ornaments)
COPY_OK = {("poseidon", "mercan")}  # breathes about its own pivot; following the figure would shift it off the rock
WARPING = {"twist"}  # effects that bend the painted art; swivel is checked separately


def lint_rules(d, god):
    """JSON-only rule lint. Returns (problems, notes)."""
    layers = {l["name"]: l for l in d["layers"]}
    greek = god in GREEK
    figure = FIGURE.get(god, god if god in layers else None)

    def follows_figure(l, seen=()):
        f = l.get("follow")
        return bool(f) and (f == figure or (f in layers and f not in seen and follows_figure(layers[f], seen + (f,))))

    problems, notes = [], []
    acc = d.get("accents", {})
    for k in ("kick_glow", "ring_opacity", "sparks", "staff_glow"):
        if acc.get(k, 0) > 0:
            (problems if greek else notes).append(f"accents.{k} = {acc[k]}" + (" (banned in the Greek volume)" if greek else " (scene-wide kick light; fine if not on the figure)"))
    for l in d["layers"]:
        n, e = l["name"], l.get("effects", {})
        on_figure = n == figure or follows_figure(l)
        for k in ("opacity", "alpha"):
            if k in l and l[k] < 1.0 and l.get("kind") != "mist" and n != "semboller":  # fog and symbol sets are see-through by nature
                problems.append(f"{n}: {k} {l[k]} below 1 (dim with gain/glow)")
        if "bass_glow" in e and ((greek and not n.startswith(("baslik", "ornament"))) or on_figure):  # title/ornament energy flicker is allowed (user, Zeus)
            problems.append(f"{n}: bass_glow {e['bass_glow']}" + (" on the figure/its lights" if on_figure else " (banned in the Greek volume)"))
        for m in l.get("motions", []):
            k = m.get("kind")
            if k == "bass_lift":
                problems.append(f"{n}: bass_lift motion (a pulse)")
            if k == "breathe":
                role = on_figure or n.startswith(("baslik", "ornament"))
                if role and (m.get("period", 0) < BREATHE_MIN_PERIOD or m.get("amount", 0) > BREATHE_MAX_AMOUNT):
                    problems.append(f"{n}: breathe {m.get('amount')}/{m.get('period')} s exceeds {BREATHE_MAX_AMOUNT}/{BREATHE_MIN_PERIOD:g} s")
                if figure and n != figure and not l.get("follow") and (god, n) not in COPY_OK and any(
                        mm.get("kind") == "breathe" and abs(mm.get("amount", 0) - m.get("amount", 0)) < 1e-9
                        and mm.get("period") == m.get("period") for mm in layers[figure].get("motions", [])):
                    problems.append(f"{n}: copies the figure's breathe instead of `follow: {figure}`")
        for k in WARPING & set(e):
            problems.append(f"{n}: warping effect '{k}'")
        sw = e.get("swivel") or l.get("swivel")
        if sw and (sw.get("amount", 0) if isinstance(sw, dict) else sw) > 0:
            problems.append(f"{n}: swivel bends the painted art")
        if "ripple" in e:
            notes.append(f"{n}: ripple (confirm it does not bend the picture)")
    return problems, notes


def main():
    scene_path = Path(sys.argv[1])
    still = sys.argv[sys.argv.index("--still") + 1] if "--still" in sys.argv else None
    d = json.loads(scene_path.read_text(encoding="utf-8"))
    W, H = d["canvas"]
    base = scene_path.parent
    layers_dir = (base / d["layers_dir"]).resolve()
    cover_path = (base / d["cover"]).resolve()
    cover = cv2.imdecode(np.fromfile(str(cover_path), np.uint8), cv2.IMREAD_COLOR) if cover_path.exists() else None
    if cover is None:  # cover missing or not found under its accented name: skip registration only
        print(f"  (cover not found: {cover_path.name}; registration check skipped)")
        cover = np.zeros((H, W, 3), np.uint8)
        no_cover = True
    else:
        no_cover = False
    cover_g = cv2.GaussianBlur(cv2.cvtColor(cover, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2)
    print(f"== {scene_path.name}: {len(d['layers'])} layers, canvas {W}x{H}")
    problems, notes = lint_rules(d, scene_path.stem)
    print("rule lint:", "clean" if not problems else f"{len(problems)} problem(s)")
    for t in problems:
        print(f"   ! {t}")
    for t in notes:
        print(f"   ~ {t}")

    def files_of(l):
        out = []
        if "file" in l:
            out.append(l["file"])
        if isinstance(l.get("closed"), dict) and "file" in l["closed"]:
            out.append(l["closed"]["file"])
        for m in l.get("morph", []) if isinstance(l.get("morph"), list) else []:
            out.append(m.get("file"))
        for v in l.get("looks", {}).get("variants", []) or []:
            out.append(v.get("file"))
        return [f for f in out if f]

    used = {f for l in d["layers"] for f in files_of(l)}
    unused = sorted(f.name for f in layers_dir.glob("*.png") if f.name not in used)
    print("unused files:", unused or "none")

    for l in d["layers"]:
        name, issues = l["name"], []
        if "file" not in l:
            print(f"  {name:22s} (kind {l.get('kind', '?')}: no single image, not measured)")
            continue
        rgba = load_layer(layers_dir / l["file"], l["key"]).astype(np.float32)
        alpha = rgba[..., 3] / 255.0
        M = rest_place(l, (W, H))
        screen = l.get("blend") == "screen"
        # --- registration (opaque-ish, non-light layers only; light layers differ from the cover by design)
        if not no_cover and not screen and (alpha > 0.9).mean() > 0.01:
            rgb = np.clip(rgba[..., :3] / np.maximum(alpha[..., None], 1e-3), 0, 255)
            g = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
            g = cv2.GaussianBlur(cv2.warpAffine(g, M, (W, H)), (0, 0), 2)
            mk = cv2.warpAffine((alpha > 0.95).astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST)
            mk = cv2.erode(mk, np.ones((5, 5), np.uint8))
            if mk.sum() > 2000:
                try:
                    T = np.eye(2, 3, dtype=np.float32)
                    cc, T = cv2.findTransformECC(cover_g, g, T, cv2.MOTION_TRANSLATION,
                                                 (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5), mk, 5)
                    if cc > 0.5 and (abs(T[0, 2]) > 3 or abs(T[1, 2]) > 3):
                        issues.append(f"off cover by ({T[0, 2]:+.1f},{T[1, 2]:+.1f}) px at rest (cc {cc:.2f})")
                except cv2.error:
                    pass
        # --- see-through objects (normal blend): partly transparent inside the object
        if not screen:
            core = cv2.dilate((alpha > 0.5).astype(np.uint8), np.ones((15, 15), np.uint8))
            core = cv2.erode(core, np.ones((15, 15), np.uint8)).astype(bool)
            if core.sum() > 0.03 * W * H:
                semi = ((alpha > 0.03) & (alpha < 0.9))[core].mean()
                if semi > 0.25:
                    issues.append(f"see-through: {semi:.0%} of the object body is semi-transparent")
        # --- bottom strip
        if l.get("origin", (0, 0))[1] >= H - 1 and (alpha[H - 60:H - 30] > 0.5).mean() > 0.05:
            low = (alpha[H - 22:H] > 0.5).mean()
            if low < 0.5 * (alpha[H - 60:H - 30] > 0.5).mean():
                issues.append(f"bottom strip: foreground thins out in the last 22 rows ({low:.0%} covered)")
        # --- edge exposure under drift + breathe
        dx, dy, br = motion_reach(l)
        s = l.get("scale", 1.0)
        for edge, (sz, c, need) in {"left/right": (W, l.get("origin", (W / 2,))[0], dx + br * W / 2),
                                     "top/bottom": (H, l.get("origin", (0, H / 2))[1], dy + br * H / 2)}.items():
            over = (s - 1.0) * (sz / 2)
            touches = (alpha[:, :3] > 0.2).any() or (alpha[:, -3:] > 0.2).any() if edge == "left/right" else \
                      (alpha[:3] > 0.2).any() or (alpha[-3:] > 0.2).any()
            if touches and need > over + 1 and not (edge == "top/bottom" and l.get("origin", (0, 0))[1] >= H - 1):
                issues.append(f"edge exposed {edge}: needs {need:.0f}px overscan, has {over:.0f}px")
        # --- reaction and opening
        e = l.get("effects", {})
        if not (REACT & set(e)) and "draw" not in e and "power" not in e and not l.get("follow"):
            issues.append("no music reaction (static brightness)")
        if not ((OPEN & set(e)) or "draw" in e):
            issues.append("lit from the first frame (no warm/appear/draw)")
        for k in ("opacity", "alpha"):
            if k in l:
                issues.append(f"has an '{k}' key = {l[k]}")
        print(f"  {name:22s} " + ("OK" if not issues else ""))
        for i in issues:
            print(f"      - {i}")

    # --- looks must stay in sync
    pats = {}
    for l in d["layers"]:
        v = l.get("looks", {}).get("variants")
        if v:
            key = json.dumps([x.get("stops") for x in v])
            pats.setdefault((l["looks"].get("every_bars"), key), []).append(l["name"])
    if len(pats) > 1:
        print("looks: different variant patterns in use (check they are meant to differ):")
        for (eb, _), names in pats.items():
            print(f"   every_bars={eb}: {names}")

    if still:
        im = cv2.imread(still)
        lum = im.astype(np.float32).mean(2)
        print(f"still: mean {lum.mean():.1f}/255, blown (>250) {(im.max(2) > 250).mean():.2%}, "
              f"darkest-corner mean {min(lum[:60, :60].mean(), lum[-60:, -60:].mean()):.0f}")


if __name__ == "__main__":
    main()
