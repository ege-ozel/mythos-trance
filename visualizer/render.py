"""Command line: report, still, preview or full render of a scene driven by a track."""
import argparse
import contextlib
import json
import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable, Iterator
from dataclasses import replace
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.ndimage import uniform_filter1d
from PIL import Image

from visualizer.assets import load_layer
from visualizer.audio import AudioFeatures, analyze_file
from visualizer.colours import ColourClock, find_sections, smooth
from visualizer.engine import Engine
from visualizer.looks import EyeClock, LookClock, MorphClock, TurnClock
from visualizer.motif import Motif
from visualizer.motion import (blink_closure, bursts, flight_at, flights, frenzies, loudest, passages,
                               rushes, summits, surges)
from visualizer.power import PowerClock, peak
from visualizer.veins import _SPAN

_TIP = (191, 240, 255)  # the light at a stroke's tip, when the drawing has no colours
_STALL = 0.25  # seconds over which a stroke must move for its tip to stay lit


def _unveils(strength, layer, at: float) -> bool:
    """Is the layer opened by the bar now: through the intro, when it asks to be."""
    return bool(layer.effects["power"].get("unveil")) and strength.in_intro(at)


def _unveiled(strength, layer, at: float) -> float:
    unveil = layer.effects["power"]["unveil"]
    return strength.unveiled(at, unveil.get("bars") if isinstance(unveil, dict) else None)


def _wake(strength, layer, at: float):
    return None if _unveils(strength, layer, at) else layer.effects["power"].get("wake")


def _opened(strength, layer, at: float) -> tuple:
    """(how much is drawn now, how much a moment ago)."""
    if _unveils(strength, layer, at):
        return _unveiled(strength, layer, at), _unveiled(strength, layer, at - _STALL)
    wake = layer.effects["power"]["wake"]
    return strength.drawn(at, wake), strength.drawn(max(at - _STALL, 0.0), wake)


def _tip_light(before: float, now: float) -> float:
    """The tip shines while the stroke moves and goes out where it stops."""
    return float(min(max((now - before) / 0.005, 0.0), 1.0))


def _yields(config: dict, draw, sections, frames: int, fps: int) -> np.ndarray:
    """Per frame, how much of a layer that gives way to a drawn layer is shown (0..1).

    While the drawn layer is whole in a section it goes out over `out_seconds`; when the
    drawing pales away it comes back over `in_seconds`. `pattern` (default [true]) says,
    drawing by drawing in turn, whether it gives way; with `hold`, between two drawings that
    both do it stays out.
    """
    pattern, hold = config.get("pattern", [True]), config.get("hold", False)
    starts = [start for start, *_ in draw._drawings]
    times = np.arange(frames) / fps
    lit = np.zeros(frames)
    for index, at in enumerate(times):
        progress, level = draw.at(at)[:2]
        shown_now = 1.0 if progress >= _SPAN else (level if progress < 0 else progress / _SPAN)
        number = int(np.searchsorted(starts, at, side="right")) - 1  # the latest drawing begun
        if progress < 0:  # paling before the next drawing
            gives = pattern[number % len(pattern)] if number >= 0 else False
            if hold and gives and pattern[(number + 1) % len(pattern)]:
                shown_now = 1.0
            elif not gives:
                shown_now = 0.0
        elif number >= 0 and not pattern[number % len(pattern)]:
            shown_now = 0.0
        elif (hold and number >= 1 and pattern[(number - 1) % len(pattern)]
              and progress < _SPAN):
            shown_now = 1.0  # out since the drawing before: stays out while this one runs
        lit[index] = shown_now
    inside = np.zeros(frames)
    for section in sections:  # in over the bar before a section, out over the bar after
        inside = np.maximum(inside, smooth((times - section.start) / section.bar + 1)
                            * smooth((section.end - times) / section.bar + 1))
    want = 1.0 - lit * inside
    out_step, in_step = 1.0 / (config["out_seconds"] * fps), 1.0 / (config["in_seconds"] * fps)
    shown, now = np.empty(frames), 1.0
    for index in range(frames):
        now = max(now - out_step, want[index]) if want[index] < now else min(now + in_step, want[index])
        shown[index] = now
    return shown


def _appeared(strength, appear: dict, at: float) -> float:
    """How far a layer has come out of nothing: from the first sound, or `after_bars` later."""
    after = appear.get("after_bars")
    if after is None:
        return strength.unveiled(at, appear["bars"])
    start = strength.begun + after * strength.bar
    return float(np.clip((at - start) / (appear["bars"] * strength.bar), 0.0, 1.0))


def _swelled(swell: dict, sections: list, at: float) -> float:
    """0..1: grown over `up_bars` as each section comes in, back over `down_bars`.

    With `every_bars` it grows again every so many bars of the section and stays grown
    until `hold_bars` from the start of each turn.
    """
    if "every_bars" in swell:
        for section in sections:
            bar = section.bar
            up, hold = swell.get("up_bars", 0.5) * bar, swell["hold_bars"] * bar
            down = swell.get("down_bars", 1) * bar
            since = at - section.start
            if 0.0 <= since and at < section.end + hold + down:
                place = since % (swell["every_bars"] * bar)
                if place < up:
                    return float(smooth(place / up))
                if place < hold:
                    return 1.0
                if place < hold + down:
                    return 1.0 - float(smooth((place - hold) / down))
        return 0.0
    level = 0.0
    for section in sections:
        up, down = swell.get("up_bars", 0.5) * section.bar, swell.get("down_bars", 2) * section.bar
        since = at - section.start
        if 0.0 <= since < up + down:
            level = max(level, float(smooth(since / up)) if since < up
                        else 1.0 - float(smooth((since - up) / down)))
    return level


def _travel(travel: dict, top, at: float) -> tuple:
    """(how far along, flash) of a layer leaving when the loudest section ends."""
    span = travel.get("bars", 2) * top.bar
    since = at - top.end
    share = float(smooth(since / span))
    landed = since - span
    flash = travel.get("flash", 3.0) * float(np.exp(-(landed / 0.3) ** 2))
    return share, flash + travel.get("glow", 0.5) * share


def _faded(fades: dict, strength, at: float) -> float:
    """Shown, then gone and back now and then: out over `out_bars`, back over `in_bars`.

    With `low` it never goes quite out: gone is that share of it."""
    low = fades.get("low", 0.0)
    return low + (1.0 - low) * _faded_fully(fades, strength, at)


def _faded_fully(fades: dict, strength, at: float) -> float:
    bar = strength.bar
    every = fades["every_bars"] * bar
    out, gone, back = (fades.get(key, default) * bar for key, default in
                       (("out_bars", 2), ("hidden_bars", 2), ("in_bars", 4)))
    since = at - strength.begun - fades.get("offset_bars", 0) * bar
    if since < 0:
        return 1.0
    place = since % every - (every - out - gone - back)
    if place < 0:
        return 1.0
    if place < out:
        return 1.0 - place / out
    if place < out + gone:
        return 0.0
    return min((place - out - gone) / back, 1.0)
from visualizer.scene import load_scene
from visualizer.veins import DrawClock

_HERE = Path(__file__).parent
_DEFAULT_SCENE = _HERE / "scenes" / "tengri.json"
_OUT = _HERE / "out"
_OUTRO_SECONDS = 8.0
_INTRO_SECONDS = 4.0
_PROGRESS_EVERY = 300
_CHECK_SIZE = (480, 270)


_SLOW_SECONDS = 6  # how long `loudness.slow` averages over


def iter_frames(engine, features: AudioFeatures, start: int, count: int) -> Iterator[np.ndarray]:
    duration = features.frames / features.fps
    # Events are planned over the whole track, so any stretch of it looks the same.
    closure, passes = blink_closure(features), flights(features)
    scene = engine.scene
    clock = motif = None
    if scene and scene.colours:
        clock = ColourClock(features, scene.colours)
        if scene.motif:
            motif = Motif(features, clock, scene.motif, scene.bead, scene.canvas, engine.size,
                          scene.titles if scene.band_mask is None else scene.band_mask,
                          scene.motif_height, scene.bead_radius)
    sections = clock.sections if clock else find_sections(features)
    surge = surges(sections, features.frames, features.fps)
    frenzy = frenzies(sections, features)
    passage = passages(sections, features.frames, features.fps)
    burst = bursts(sections, features.frames, features.fps)
    swing = passages(sections, features.frames, features.fps, ease_bars=(2, 6))
    rush, summit = rushes(sections, features), summits(features)
    heard_slowly = np.zeros(features.frames) if features.intensity is None else uniform_filter1d(
        features.intensity, _SLOW_SECONDS * features.fps, mode="nearest")
    top = loudest(sections, features)
    layers = scene.layers if scene else ()
    looks = {layer.name: LookClock(sections, layer.looks, features.kick_times)
             if "variants" in layer.looks else MorphClock(sections, layer.looks)
             for layer in layers if layer.looks}
    eyes = {}
    for layer in layers:
        if "eyes" in layer.effects:
            morph = looks.get(layer.name)
            eyes[layer.name] = EyeClock(sections, layer.effects["eyes"],
                                        morph if isinstance(morph, MorphClock) else None)
    draws = {layer.name: DrawClock(sections, layer.effects["draw"])
             for layer in layers if "draw" in layer.effects}
    turns = {layer.name: TurnClock(sections, layer.effects["turns"])
             for layer in layers if "turns" in layer.effects}
    powered = [layer for layer in layers if "power" in layer.effects]
    appearing = [layer for layer in layers if "appear" in layer.effects]
    fading = [layer for layer in layers if "fades" in layer.effects]
    swelling = [layer for layer in layers if "swell" in layer.effects]
    travelling = [layer for layer in layers if "travel" in layer.effects] if top else []
    # "yields": shown less while another layer's drawing is whole; "through" shows the rest.
    yielding = {layer.name: (_yields(layer.effects["yields"], draws[layer.effects["yields"]["to"]],
                                     sections, features.frames, features.fps),
                             layer.effects["yields"].get("low", 0.0),
                             layer.effects["yields"].get("through", False))
                for layer in layers if "yields" in layer.effects}
    strength = PowerClock(features, sections) if powered or appearing or fading else None
    for index in range(start, start + count):
        at = index / features.fps
        outro = min(max((at - (duration - _OUTRO_SECONDS)) / _OUTRO_SECONDS, 0.0), 1.0)
        heard = replace(features.at(index), surge=float(surge[index]), frenzy=float(frenzy[index]),
                        passages=float(passage[index]), swing=float(swing[index]), burst=float(burst[index]),
                        rush=float(rush[index]), summit=float(summit[index]),
                        slow=float(heard_slowly[index]))
        shown = dict(looks={name: look.at(at) for name, look in looks.items()},
                     eyes={name: shine.at(at) for name, shine in eyes.items()},
                     draws={name: draw.at(at) for name, draw in draws.items()},
                     turns={name: turn.at(at) for name, turn in turns.items()})
        if strength:
            level = strength.at(at)
            for layer in powered:
                _at_its_strongest(layer, peak(level), shown)
            for layer in powered:  # a waking layer is drawn out of nothing
                wake = layer.effects["power"].get("wake")
                if wake is not None and layer.name in shown["draws"]:
                    part, before = _opened(strength, layer, at)
                    if part < 1.0:
                        colour = (draws[layer.name].at(at)[2:] or (_TIP,))[0]
                        shown["draws"][layer.name] = (part * _SPAN, 0.0, colour,
                                                      _tip_light(before, part))
                    elif _unveils(strength, layer, at):  # opened: whole until the entry
                        shown["draws"][layer.name] = (2.0, 1.0)
            shown.update(power={layer.name: strength.for_layer(
                                    at, _wake(strength, layer, at),
                                    layer.effects["power"].get("keep", 0.0))
                                for layer in powered},
                         pulses=strength.pulses(at),
                         appear={layer.name: float(smooth(_appeared(  # out of nothing
                                     strength, layer.effects["appear"], at)))
                                 for layer in appearing})
            for layer in fading:
                if layer in travelling and at >= top.start:
                    continue  # on its way, and then for good, it stays in sight
                shown["appear"][layer.name] = (shown["appear"].get(layer.name, 1.0)
                                               * float(smooth(_faded(layer.effects["fades"],
                                                                     strength, at))))
        if yielding:
            shown.setdefault("appear", {})
            for name, (share, low, through) in yielding.items():
                part = share[index] if not through else 1.0 - share[index]
                shown["appear"][name] = shown["appear"].get(name, 1.0) * (low + (1.0 - low) * part)
        if swelling:
            shown["swell"] = {layer.name: _swelled(layer.effects["swell"], sections, at)
                              for layer in swelling}
        if travelling:
            shown["travel"] = {layer.name: _travel(layer.effects["travel"], top, at)
                               for layer in travelling}
        frame = engine.render(at, heard, outro, blink=float(closure[index]),
                              flight=flight_at(passes, at),
                              colours=clock.at(index) if clock else None, **shown)
        yield motif.apply(frame, index) if motif else frame


def _at_its_strongest(layer, share: float, shown: dict) -> None:
    """Take a layer's slow changes towards their strongest by `share`."""
    name = layer.name
    if name in shown["turns"]:
        most = max(layer.effects["turns"]["gains"])
        shown["turns"][name] += (most - shown["turns"][name]) * share
    if name in shown["eyes"]:
        most = max(layer.effects["eyes"]["flare"], shown["eyes"][name])
        shown["eyes"][name] += (most - shown["eyes"][name]) * share
    if name in shown["looks"]:
        out, coming, mix, opacity = shown["looks"][name]
        if "variants" in layer.looks:  # a recoloured layer stops paling
            opacity += (1 - opacity) * share
        else:  # a layer with a second painting shows it
            mix += (1 - mix) * share
        shown["looks"][name] = out, coming, mix, opacity


def encode(frames: Iterable[np.ndarray], out_path: Path, audio_path: Path,
           start_seconds: float, duration: float,
           size: tuple[int, int] = (1920, 1080), fps: int = 30) -> Path:
    """Pipe frames and the matching stretch of audio into an MP4; return where it landed."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    partial = out_path.with_name(out_path.stem + ".partial.mp4")
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
        "-r", str(fps), "-i", "-",
        "-ss", f"{start_seconds:.6f}", "-t", f"{duration:.6f}", "-i", str(audio_path),
        "-map", "0:v:0", "-map", "1:a:0",
        # Convert with the BT.709 matrix and say so on every colour tag.
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,"
               "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "aac", "-b:a", "320k", "-t", f"{duration:.6f}",
        "-movflags", "+faststart", str(partial),
    ]
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errors,
            # Ctrl+C is ours to handle, so FFmpeg cannot finish a half video by itself.
            creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        try:
            cut_short = False
            for frame in frames:
                try:
                    process.stdin.write(frame.tobytes())
                except OSError:  # FFmpeg has already exited
                    cut_short = True
                    break
            try:
                process.stdin.close()
            except OSError:
                cut_short = True
            code = process.wait()
            if code != 0 or cut_short:
                errors.seek(0)
                message = errors.read().decode("utf-8", "replace").strip()
                raise RuntimeError(f"ffmpeg failed (exit code {code}):\n{message}")
        except BaseException:
            process.kill()
            process.wait()
            with contextlib.suppress(OSError):  # unflushed bytes have nowhere to go
                process.stdin.close()
            partial.unlink(missing_ok=True)
            raise
    return _publish(partial, out_path)


def _publish(partial: Path, out_path: Path) -> Path:
    """Give a finished video its name; never lose it because that name is in use."""
    try:
        os.replace(partial, out_path)
        return out_path
    except PermissionError:  # Windows: the old file is open, e.g. in a player
        number = 2
        while (spare := out_path.with_name(f"{out_path.stem}_{number}{out_path.suffix}")).exists():
            number += 1
        os.rename(partial, spare)
        print(f"{out_path.name} açık olduğu için video {spare.name} adıyla kaydedildi.")
        return spare


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    if args.mode == "layers":
        _check_layers(Path(args.scene), args.layers,
                      Path(args.out) if args.out
                      else _OUT / Path(args.scene).stem / "layers_check.png")
        return 0
    features = analyze_file(args.audio)

    if args.mode == "report":
        _report(features)
        return 0

    scene_path = Path(args.scene)
    suffix = ".png" if args.mode == "still" else ".mp4"
    out_path = (Path(args.out) if args.out
                else _OUT / scene_path.stem / f"{scene_path.stem}_{args.mode}{suffix}")
    track = f"{_clock(features.frames / features.fps)}"

    if args.mode == "still":
        start = round(args.at * features.fps)
        if not 0 <= start < features.frames:
            print(f"{args.at} sn parçanın dışında (parça {track}).")
            return 2
        count = 1
    elif args.mode == "preview":
        start = round(args.start * features.fps)
        count = min(round(args.seconds * features.fps), features.frames - start)
        if start < 0 or count <= 0:
            print(f"{args.start} sn'den {args.seconds} sn'lik deneme çıkmıyor (parça {track}).")
            return 2
    else:
        start, count = 0, features.frames

    scene = load_scene(scene_path, args.layers)
    with Engine(scene) as engine:
        engine.intro_seconds = _INTRO_SECONDS
        frames = iter_frames(engine, features, start, count)
        if args.mode == "still":
            out_path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(next(frames)).save(out_path)
        else:
            out_path = encode(_with_progress(frames, count), out_path, args.audio,
                              start / features.fps, count / features.fps, fps=features.fps)
    print(f"Hazır: {out_path}")
    return 0


def _parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--audio", required=True, type=Path, help="parça (WAV)")
    files = argparse.ArgumentParser(add_help=False)
    files.add_argument("--scene", default=_DEFAULT_SCENE, type=Path, help="sahne ayarı (JSON)")
    files.add_argument("--layers", type=Path, help="katman görsellerinin klasörü")
    files.add_argument("--out", type=Path, help="çıktı dosyası")
    drawing = argparse.ArgumentParser(add_help=False, parents=[common, files])

    parser = argparse.ArgumentParser(prog="python -m visualizer.render")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("report", parents=[common], help="10 saniyelik ses özeti")
    still = modes.add_parser("still", parents=[drawing], help="tek kare (PNG)")
    still.add_argument("--at", required=True, type=float, help="saniye")
    preview = modes.add_parser("preview", parents=[drawing], help="kısa deneme videosu")
    preview.add_argument("--start", required=True, type=float, help="başlangıç saniyesi")
    preview.add_argument("--seconds", default=20.0, type=float, help="uzunluk")
    modes.add_parser("full", parents=[drawing], help="tüm parça")
    modes.add_parser("layers", parents=[files], help="katmanları ayıklayıp kontrol sayfası çıkar")
    return parser


def _report(features: AudioFeatures) -> None:
    window = 10 * features.fps
    times = features.kick_times
    for first in range(0, features.frames, window):
        at = first / features.fps
        kicks = int(((times >= at) & (times < at + 10)).sum())
        part = slice(first, first + window)
        print(f"{_clock(at)}  kick={kicks:3d}  bass={features.bass[part].mean():.2f}  "
              f"energy={features.energy[part].mean():.2f}")


def _check_layers(scene_path: Path, folder: Path | None, out_path: Path) -> None:
    """One row per layer: keyed over magenta, and one of its edges enlarged."""
    config = json.loads(scene_path.read_text(encoding="utf-8"))
    folder = folder or scene_path.parent / config["layers_dir"]
    files = []
    for entry in config["layers"]:
        if "file" in entry:
            files.append((entry["file"], entry["key"]))
        if "closed" in entry:
            files.append((entry["closed"]["file"], entry["key"]))

    rows = []
    for name, key in files:
        if not (folder / name).is_file():
            print(f"eksik: {name}")
            continue
        try:
            rgba = load_layer(folder / name, key).astype(np.float32)
        except ValueError as error:
            print(error)
            continue
        flat = rgba[..., :3] + np.array((255, 0, 255), np.float32) * (1 - rgba[..., 3:] / 255)
        picture = Image.fromarray(np.clip(np.round(flat), 0, 255).astype(np.uint8))
        edge = np.argwhere((rgba[..., 3] > 0) & (rgba[..., 3] < 255))
        y, x = edge[len(edge) // 2] if len(edge) else (picture.height // 2, picture.width // 2)
        crop = picture.crop((x - 60, y - 34, x + 60, y + 34))
        row = Image.new("RGB", (2 * _CHECK_SIZE[0] + 6, _CHECK_SIZE[1]), (255, 255, 255))
        whole = picture.copy()
        whole.thumbnail(_CHECK_SIZE)
        row.paste(whole, (0, 0))
        row.paste(crop.resize(_CHECK_SIZE, Image.NEAREST), (_CHECK_SIZE[0] + 6, 0))
        rows.append(row)
        covered = (rgba[..., 3] > 127).mean()
        print(f"{name}: {picture.width}x{picture.height}, doluluk %{100 * covered:.1f}")

    sheet = Image.new("RGB", (2 * _CHECK_SIZE[0] + 6, max(len(rows), 1) * (_CHECK_SIZE[1] + 6)),
                      (255, 255, 255))
    for number, row in enumerate(rows):
        sheet.paste(row, (0, number * (_CHECK_SIZE[1] + 6)))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    print(f"Hazır: {out_path}")


def _with_progress(frames: Iterable[np.ndarray], total: int) -> Iterator[np.ndarray]:
    began = time.perf_counter()
    for done, frame in enumerate(frames, 1):
        yield frame
        if done % _PROGRESS_EVERY == 0 or done == total:
            rate = done / max(time.perf_counter() - began, 1e-6)
            print(f"{done}/{total} kare, {rate:.1f} kare/sn, "
                  f"kalan {_clock((total - done) / rate)}", flush=True)


def _clock(seconds: float) -> str:
    minutes, rest = divmod(int(seconds), 60)
    return f"{minutes}:{rest:02d}"


if __name__ == "__main__":
    sys.exit(main())
