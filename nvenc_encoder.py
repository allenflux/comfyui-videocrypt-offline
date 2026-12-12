"""Direct FFmpeg MP4 encoding for VideoEncrypt with NVENC acceleration and CPU fallback."""
from fractions import Fraction
import os
import shutil
import subprocess
import tempfile

import numpy as np

PRELOAD_ENV = "VIDEO_TRANSCODE_PRELOAD"
DEFAULT_PRELOAD_LIBRARY = "/usr/local/lib/libnvenc_gpu_filter.so"
NVENC_ENABLE_ENV = "VIDEOCRYPT_NVENC"
FFMPEG_BINARY_ENV = "VIDEO_TRANSCODE_FFMPEG"
NVENC_FFMPEG_THREADS = 4
CPU_FALLBACK_THREADS = 4

FORMAT_ENCODERS = {
    "video/h264-mp4": ("h264_nvenc", "libx264"),
    "video/h265-mp4": ("hevc_nvenc", "libx265"),
}
NVENC_MAX_DIMENSIONS = {"h264_nvenc": 4096, "hevc_nvenc": 8192}
NVENC_MIN_DIMENSION = 160
NVENC_PRESET_MAP = {
    "ultrafast": "p1",
    "superfast": "p1",
    "veryfast": "p2",
    "faster": "p3",
    "fast": "p3",
    "medium": "p4",
    "slow": "p5",
    "slower": "p6",
    "veryslow": "p7",
}
_NVENC_PROBE_CACHE: dict[tuple[str, str, str | None], tuple[bool, str]] = {}


def _imageio_ffmpeg_binary() -> str | None:
    try:
        import imageio_ffmpeg
        path = imageio_ffmpeg.get_ffmpeg_exe()
        return path if path and os.path.isfile(path) else None
    except Exception:
        return None


def ffmpeg_binary() -> str:
    """Prefer system FFmpeg (with NVENC on GPU pods); fall back to imageio_ffmpeg."""
    env_bin = os.environ.get(FFMPEG_BINARY_ENV, "").strip()
    if env_bin:
        found = shutil.which(env_bin)
        if found:
            return found
    system_bin = shutil.which("ffmpeg")
    if system_bin:
        return system_bin
    bundled = _imageio_ffmpeg_binary()
    if bundled:
        return bundled
    raise RuntimeError("FFmpeg executable not found for VideoEncrypt.")


def nvenc_enabled_by_env() -> bool:
    value = os.environ.get(NVENC_ENABLE_ENV, "1").strip().lower()
    return value not in ("0", "false", "off", "no")


def nvenc_preload_library() -> str | None:
    """Return the NVENC GPU filter preload library when present on disk."""
    if PRELOAD_ENV in os.environ:
        library = os.environ.get(PRELOAD_ENV, "").strip()
        if not library or library.lower() in ("none", "off", "0", "false"):
            return None
        return library if os.path.isfile(library) else None
    return DEFAULT_PRELOAD_LIBRARY if os.path.isfile(DEFAULT_PRELOAD_LIBRARY) else None


def nvenc_ffmpeg_environment(base_env: dict[str, str] | None = None) -> dict[str, str] | None:
    library = nvenc_preload_library()
    if library is None:
        return None
    env = dict(os.environ if base_env is None else base_env)
    existing = env.get("LD_PRELOAD", "").strip()
    parts = [part for part in existing.split(":") if part]
    if library in parts:
        return env
    env["LD_PRELOAD"] = f"{library}:{existing}" if existing else library
    return env


def probe_nvenc_encoder(binary: str, encoder: str, timeout: int = 10) -> tuple[bool, str]:
    preload = nvenc_preload_library()
    key = (binary, encoder, preload)
    cached = _NVENC_PROBE_CACHE.get(key)
    if cached is not None:
        return cached
    command = [
        binary, "-v", "error", "-nostdin",
        "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.04:r=25",
        "-frames:v", "1", "-pix_fmt", "yuv420p",
        "-c:v", encoder, "-f", "null", "-",
    ]
    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            env=nvenc_ffmpeg_environment(),
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        outcome = (False, str(exc))
    else:
        if result.returncode == 0:
            outcome = (True, "")
        else:
            detail = (result.stderr or result.stdout or f"exit code {result.returncode}").strip()
            outcome = (False, detail[-400:])
    _NVENC_PROBE_CACHE[key] = outcome
    return outcome


def _rational_fps(fps: float) -> str:
    rate = Fraction(str(fps)).limit_denominator(100000)
    return str(rate.numerator) if rate.denominator == 1 else f"{rate.numerator}/{rate.denominator}"


def resolve_nvenc_pix_fmt(output_format: str, pix_fmt: str) -> str | None:
    """Return NVENC-compatible pixel format, or None if CPU fallback is required."""
    if output_format == "video/h264-mp4":
        if pix_fmt in ("auto", "yuv420p"):
            return "yuv420p"
        # H.264 NVENC does not support 10-bit; fall back to CPU libx264 to honor yuv420p10le.
        return None
    if output_format == "video/h265-mp4":
        if pix_fmt in ("auto", "yuv420p"):
            return "yuv420p"
        if pix_fmt == "yuv420p10le":
            return "p010le"
        return None
    return None


def can_use_nvenc(binary: str, output_format: str, width: int, height: int, pix_fmt: str) -> tuple[bool, str]:
    if not nvenc_enabled_by_env():
        return (False, f"disabled via {NVENC_ENABLE_ENV}")
    if output_format not in FORMAT_ENCODERS:
        return (False, f"unsupported format {output_format}")
    nvenc_encoder, _ = FORMAT_ENCODERS[output_format]
    if min(width, height) < NVENC_MIN_DIMENSION:
        return (False, f"{width}x{height} below NVENC min dimension {NVENC_MIN_DIMENSION}")
    max_dim = NVENC_MAX_DIMENSIONS[nvenc_encoder]
    if max(width, height) > max_dim:
        return (False, f"{width}x{height} exceeds {nvenc_encoder} max dimension {max_dim}")
    if resolve_nvenc_pix_fmt(output_format, pix_fmt) is None:
        return (False, f"{nvenc_encoder} does not support pix_fmt={pix_fmt}")
    return probe_nvenc_encoder(binary, nvenc_encoder)


def build_encode_command(
    binary: str,
    output_path: str,
    output_format: str,
    width: int,
    height: int,
    fps: float,
    pix_fmt: str,
    crf: int,
    preset: str,
    metadata_enabled: bool,
    use_nvenc: bool,
) -> list[str]:
    nvenc_encoder, cpu_encoder = FORMAT_ENCODERS[output_format]
    fps_str = _rational_fps(fps)
    args = [
        binary, "-v", "error", "-nostdin", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}",
        "-r", fps_str,
        "-i", "pipe:0",
    ]
    if use_nvenc:
        out_pix_fmt = resolve_nvenc_pix_fmt(output_format, pix_fmt) or "yuv420p"
        cq = max(1, min(51, int(crf)))
        nvenc_preset = NVENC_PRESET_MAP.get(preset, "p4")
        args.extend([
            "-c:v", nvenc_encoder,
            "-threads", str(NVENC_FFMPEG_THREADS),
            "-preset", nvenc_preset,
            "-rc", "vbr",
            "-cq", str(cq),
            "-b:v", "0",
            "-pix_fmt", out_pix_fmt,
        ])
    else:
        out_pix_fmt = "yuv420p" if pix_fmt == "auto" else pix_fmt
        args.extend([
            "-c:v", cpu_encoder,
            "-threads", str(CPU_FALLBACK_THREADS),
            "-crf", str(int(crf)),
            "-preset", preset,
            "-pix_fmt", out_pix_fmt,
        ])
        if cpu_encoder == "libx265":
            # Prevent x265 from spawning 64+ NUMA threads on 128-core hosts (avoids CPU contention and tiny-frame crashes).
            args.extend(["-x265-params", f"pools={CPU_FALLBACK_THREADS}:log-level=error"])
    if output_format == "video/h265-mp4":
        args.extend(["-tag:v", "hvc1"])
    if not metadata_enabled:
        args.extend(["-map_metadata", "-1"])
    args.extend(["-r", fps_str, "-movflags", "+faststart", "-f", "mp4", output_path])
    return args


def _run_pipe_encode(args: list[str], frames_u8: list[np.ndarray], env: dict[str, str] | None) -> None:
    with tempfile.TemporaryFile() as stderr_file:
        process = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=stderr_file,
            env=env,
        )
        broken_pipe = False
        try:
            assert process.stdin is not None
            for frame in frames_u8:
                contiguous = np.ascontiguousarray(frame)
                try:
                    process.stdin.write(contiguous.tobytes())
                except BrokenPipeError:
                    broken_pipe = True
                    break
        finally:
            if process.stdin is not None:
                try:
                    process.stdin.close()
                except Exception:
                    pass
            returncode = process.wait()
        if returncode != 0 or broken_pipe:
            stderr_file.seek(0)
            detail = stderr_file.read().decode(errors="replace").strip()[-1000:]
            raise RuntimeError(f"FFmpeg encode failed (exit {returncode}): {detail}")


def encode_mp4_frames(
    frames_u8: list[np.ndarray],
    output_path: str,
    output_format: str,
    fps: float,
    pix_fmt: str = "auto",
    crf: int = 23,
    preset: str = "medium",
    metadata_enabled: bool = True,
) -> str:
    """Encode uint8 RGB frames to MP4 using NVENC when available, falling back to CPU."""
    if not frames_u8:
        raise ValueError("Cannot encode empty frame sequence.")
    height, width = frames_u8[0].shape[:2]
    binary = ffmpeg_binary()
    nvenc_encoder, cpu_encoder = FORMAT_ENCODERS[output_format]

    nvenc_ok, reason = can_use_nvenc(binary, output_format, width, height, pix_fmt)
    if nvenc_ok:
        args = build_encode_command(
            binary, output_path, output_format, width, height, fps,
            pix_fmt, crf, preset, metadata_enabled, use_nvenc=True,
        )
        try:
            _run_pipe_encode(args, frames_u8, env=nvenc_ffmpeg_environment())
            print(
                f"### VideoCrypt: Encoded {len(frames_u8)} frames with {nvenc_encoder} "
                f"(preload={nvenc_preload_library() or 'none'})",
                flush=True,
            )
            return nvenc_encoder
        except Exception as exc:
            print(
                f"### VideoCrypt: {nvenc_encoder} runtime encode failed ({exc}); "
                f"falling back to {cpu_encoder}.",
                flush=True,
            )
    else:
        print(
            f"### VideoCrypt: Using CPU {cpu_encoder} ({reason}).",
            flush=True,
        )

    cpu_binary = binary
    if cpu_encoder == "libx265" and min(width, height) < 64:
        # Ubuntu 24.04 system libx265-199 has a heap corruption bug on <64px frames;
        # prefer imageio-ffmpeg's bundled build when available.
        bundled = _imageio_ffmpeg_binary()
        if bundled:
            cpu_binary = bundled

    cpu_args = build_encode_command(
        cpu_binary, output_path, output_format, width, height, fps,
        pix_fmt, crf, preset, metadata_enabled, use_nvenc=False,
    )
    try:
        _run_pipe_encode(cpu_args, frames_u8, env=None)
    except RuntimeError:
        bundled = _imageio_ffmpeg_binary()
        if bundled and bundled != cpu_binary:
            fallback_args = build_encode_command(
                bundled, output_path, output_format, width, height, fps,
                pix_fmt, crf, preset, metadata_enabled, use_nvenc=False,
            )
            _run_pipe_encode(fallback_args, frames_u8, env=None)
        else:
            raise
    return cpu_encoder
