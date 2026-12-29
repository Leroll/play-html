"""Render native frames from the delivery .blend and assemble the silent film using FFmpeg."""

import argparse
import json
from pathlib import Path
import statistics
import struct
import subprocess
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "drafts"
MOVIE = ROOT / "out" / "first-watch.mp4"
STARTS = (1, 109, 205, 289, 361)
N = 456
RATE = 24
WIDTH, HEIGHT = 2560, 1440


def frame_path(frame):
    return FRAMES / f"motion-{frame:04}.png"


def render():
    import bpy

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import cycles_device

    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--range", type=int, nargs=2)
    group.add_argument("--frames", type=int, nargs="+")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    scene = bpy.context.scene
    if not bpy.app.background or not bpy.data.filepath or "First Watch" not in scene.name:
        raise RuntimeError("Start a new Blender process in the background with the delivery .blend")
    shots = {marker.frame: marker.camera for marker in scene.timeline_markers}
    if tuple(sorted(shots)) != STARTS or scene.frame_end != N or scene.render.fps != RATE:
        raise RuntimeError("Expected the original camera markers, duration and frame rate")
    begin, end = args.range or [1, N]
    frames = args.frames or range(begin, end + 1)
    if not frames or min(frames) < 1 or max(frames) > N:
        parser.error("Invalid frame range")
    cy, r = scene.cycles, scene.render
    cycles_device(cy, args.cpu)
    cy.samples = 32
    cy.adaptive_threshold = 0.0125
    cy.adaptive_min_samples = 5
    r.resolution_x = WIDTH
    r.resolution_y = HEIGHT
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 18
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.375
    r.use_persistent_data = True
    FRAMES.mkdir(parents=True, exist_ok=True)
    start = monotonic()
    for i, f in enumerate(frames):
        scene.frame_set(f)
        expected = shots[max(k for k in shots if k <= f)]
        if scene.camera != expected:
            raise RuntimeError(f"Camera marker missed at {f}")
        r.filepath = str(frame_path(f))
        bpy.ops.render.render(write_still=True)
        elapsed = monotonic() - start
        print(
            "Frame",
            f,
            scene.camera.name,
            round(elapsed, 2),
            "s /",
            round(elapsed / (i + 1), 2),
            "s per frame",
            flush=True,
        )


def inspect(movie=MOVIE):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(movie)]
        )
    )
    streams = info["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    spec = (
        video["codec_name"],
        video["width"],
        video["height"],
        video["r_frame_rate"],
        int(video["nb_frames"]),
        video["pix_fmt"],
        video["color_space"],
    )
    print("Film", spec, info["format"]["duration"], "seconds")
    if spec != ("h264", WIDTH, HEIGHT, f"{RATE}/1", N, "yuv420p", "bt709"):
        raise RuntimeError("The film does not match the render settings")
    if (
        any(s["codec_type"] == "audio" for s in streams)
        or abs(float(info["format"]["duration"]) - N / RATE) > 0.001
    ):
        raise RuntimeError("Unexpected audio or duration")
    # Decode every frame. Look for single-frame flashes and broken camera interpolation.
    filters = "scale=480:270:flags=area,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-"
    stats = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(movie),
            "-vf",
            filters,
            "-an",
            "-f",
            "null",
            "-",
        ],
        text=True,
    )
    differences = {
        i + 2: float(v.split("=")[1])
        for i, v in enumerate(line for line in stats.splitlines() if line.startswith("lavfi.signalstats.YAVG="))
    }
    if len(differences) != N - 1:
        raise RuntimeError("Incomplete decode")
    cuts = tuple(sorted(sorted(differences, key=differences.get, reverse=True)[:4]))
    print("Largest changes at", cuts)
    for a, b in zip(STARTS, (*STARTS[1:], N + 1)):
        values = [differences[i] for i in range(a + 1, b)]
        peak = max(range(a + 1, b), key=differences.get)
        median = statistics.median(values)
        print(
            "Shot",
            a,
            "to",
            b - 1,
            "median absolute luma change",
            round(median, 3),
            "max",
            round(max(values), 3),
            "at",
            peak,
        )
        if max(values) > max(4.6 * median, 11.0):
            raise RuntimeError(f"Review the change at frame {peak}")
    if cuts != STARTS[1:]:
        raise RuntimeError("Check cuts and frame continuity")


def assemble():
    for f in range(1, N + 1):
        with frame_path(f).open("rb") as handle:
            header = handle.read(26)
        if not header.startswith(b"\x89PNG\r\n\x1a\n") or struct.unpack(">IIBB", header[16:]) != (
            WIDTH,
            HEIGHT,
            8,
            2,
        ):
            raise ValueError(f"Incorrect source format at frame {f}")
    timeline = ",".join(str((i - 1) / RATE) for i in STARTS)
    MOVIE.parent.mkdir(exist_ok=True)
    output = FRAMES / "film-encoded.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-framerate",
            str(RATE),
            "-start_number",
            "1",
            "-i",
            str(FRAMES / "motion-%04d.png"),
            "-frames:v",
            str(N),
            "-vf",
            "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "14",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            "-force_key_frames",
            timeline,
            "-metadata",
            "title=The First Watch",
            "-an",
            str(output),
        ],
        check=True,
    )
    inspect(output)
    output.replace(MOVIE)


if __name__ == "__main__":
    if sys.argv[1:] == ["assemble"]:
        assemble()
    elif sys.argv[1:] == ["inspect"]:
        inspect()
    else:
        render()
