"""Command line: report, still, preview or full render of a scene driven by a track."""
import argparse
import contextlib
import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable, Iterator
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

from visualizer.audio import AudioFeatures, analyze_file
from visualizer.engine import Engine
from visualizer.scene import FOG, LOCK, NEBULA, SKY, Scene, load_scene

_HERE = Path(__file__).parent
_DEFAULT_SCENE = _HERE / "scenes" / "tengri.json"
_OUT = _HERE / "out"
_OUTRO_SECONDS = 8.0
_PROGRESS_EVERY = 300
_TINTS = {NEBULA: (255, 0, 255), SKY: (0, 90, 255), FOG: (0, 255, 90), LOCK: (255, 40, 0)}


def iter_frames(engine, features: AudioFeatures, start: int, count: int) -> Iterator[np.ndarray]:
    duration = features.frames / features.fps
    for index in range(start, start + count):
        at = index / features.fps
        outro = min(max((at - (duration - _OUTRO_SECONDS)) / _OUTRO_SECONDS, 0.0), 1.0)
        yield engine.render(at, features.at(index), outro)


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
    features = analyze_file(args.audio)

    if args.mode == "report":
        _report(features)
        return 0

    scene_path = Path(args.scene)
    suffix = ".png" if args.mode == "still" else ".mp4"
    out_path = Path(args.out) if args.out else _OUT / f"{scene_path.stem}_{args.mode}{suffix}"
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

    scene = load_scene(scene_path, args.image)
    with Engine(scene) as engine:
        frames = iter_frames(engine, features, start, count)
        if args.mode == "still":
            _save_still(next(frames), scene, out_path, args.debug_masks)
        else:
            out_path = encode(_with_progress(frames, count), out_path, args.audio,
                              start / features.fps, count / features.fps, fps=features.fps)
    print(f"Hazır: {out_path}")
    return 0


def _parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--audio", required=True, type=Path, help="parça (WAV)")
    drawing = argparse.ArgumentParser(add_help=False, parents=[common])
    drawing.add_argument("--scene", default=_DEFAULT_SCENE, type=Path, help="sahne ayarı (JSON)")
    drawing.add_argument("--image", type=Path, help="sahnedeki görselin yerine")
    drawing.add_argument("--out", type=Path, help="çıktı dosyası")

    parser = argparse.ArgumentParser(prog="python -m visualizer.render")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("report", parents=[common], help="10 saniyelik ses özeti")
    still = modes.add_parser("still", parents=[drawing], help="tek kare (PNG)")
    still.add_argument("--at", required=True, type=float, help="saniye")
    still.add_argument("--debug-masks", action="store_true", help="maskeleri ve noktaları göster")
    preview = modes.add_parser("preview", parents=[drawing], help="kısa deneme videosu")
    preview.add_argument("--start", required=True, type=float, help="başlangıç saniyesi")
    preview.add_argument("--seconds", default=20.0, type=float, help="uzunluk")
    modes.add_parser("full", parents=[drawing], help="tüm parça")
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


def _save_still(frame: np.ndarray, scene: Scene, out_path: Path, debug_masks: bool) -> None:
    if debug_masks:
        tinted = frame.astype(np.float32)
        for channel, tint in _TINTS.items():
            alpha = scene.masks[:, :, channel:channel + 1] / 255.0 * 0.45
            tinted = tinted * (1 - alpha) + np.array(tint, np.float32) * alpha
        picture = Image.fromarray(np.round(tinted).astype(np.uint8))
        draw = ImageDraw.Draw(picture)
        for (x, y), radius in ((scene.eye, scene.iris_radius), (scene.staff, 12), (scene.bead, 12)):
            draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                         outline=(255, 255, 0), width=2)
            draw.line((x - 8, y, x + 8, y), fill=(255, 255, 0), width=2)
            draw.line((x, y - 8, x, y + 8), fill=(255, 255, 0), width=2)
    else:
        picture = Image.fromarray(frame)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    picture.save(out_path)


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
