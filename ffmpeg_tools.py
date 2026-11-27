from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def ensure_ffmpeg_available() -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg was not found on PATH. Please install ffmpeg first.")


def extract_last_frame(video_path: str | Path, output_image: str | Path) -> Path:
    ensure_ffmpeg_available()
    src = Path(video_path)
    dst = Path(output_image)
    if not src.exists():
        raise FileNotFoundError(f"Video file not found: {src}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-sseof",
        "-0.1",
        "-i",
        str(src),
        "-update",
        "1",
        "-q:v",
        "2",
        str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return dst


def normalize_clip(
    input_video: str | Path,
    output_video: str | Path,
    width: int,
    height: int,
    fps: int = 30,
) -> Path:
    ensure_ffmpeg_available()
    src = Path(input_video)
    dst = Path(output_video)
    if not src.exists():
        raise FileNotFoundError(f"Input clip not found: {src}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    vf_filter = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},format=yuv420p"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src),
        "-vf",
        vf_filter,
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "20",
        "-an",
        str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return dst


def concat_clips(
    clip_paths: list[str | Path],
    output_video: str | Path,
    voiceover_path: str | Path | None = None,
) -> Path:
    ensure_ffmpeg_available()
    if not clip_paths:
        raise ValueError("At least one clip is required to build final video.")

    dst = Path(output_video)
    dst.parent.mkdir(parents=True, exist_ok=True)
    concat_list_file = dst.parent / "clips_concat.txt"

    lines = [f"file '{Path(p).resolve().as_posix()}'" for p in clip_paths]
    concat_list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    merged_silent = dst.parent / "_merged_silent.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list_file),
            "-c",
            "copy",
            str(merged_silent),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if voiceover_path:
        vo = Path(voiceover_path)
        if not vo.exists():
            raise FileNotFoundError(f"Voiceover file not found: {vo}")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(merged_silent),
                "-i",
                str(vo),
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-shortest",
                str(dst),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        merged_silent.unlink(missing_ok=True)
    else:
        merged_silent.replace(dst)

    concat_list_file.unlink(missing_ok=True)
    return dst
