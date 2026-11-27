from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ffmpeg_tools import concat_clips, extract_last_frame, normalize_clip
from .storyboard import Storyboard


def run_pipeline(storyboard_path: str | Path, output_dir: str | Path) -> dict[str, object]:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    board = Storyboard.from_json_file(storyboard_path)
    prompts = board.build_shot_prompts()

    prompts_file = out_dir / "shot_prompts.json"
    prompts_file.write_text(json.dumps(prompts, indent=2), encoding="utf-8")

    normalized_clips: list[Path] = []
    extracted_frames: list[Path] = []

    width, height = board.resolution
    for shot in board.shots:
        if not shot.clip_path:
            continue
        clip_file = Path(shot.clip_path)
        if not clip_file.exists():
            raise FileNotFoundError(f"Missing clip for {shot.id}: {clip_file}")

        frame_out = out_dir / "frames" / f"{shot.id}_last_frame.png"
        extracted_frames.append(extract_last_frame(clip_file, frame_out))

        norm_out = out_dir / "normalized" / f"{shot.id}_norm.mp4"
        normalized_clips.append(normalize_clip(clip_file, norm_out, width, height))

    final_video: Path | None = None
    if normalized_clips:
        final_video = concat_clips(
            normalized_clips,
            out_dir / "final_output.mp4",
            voiceover_path=board.voiceover_path,
        )

    return {
        "title": board.title,
        "prompts_file": str(prompts_file),
        "frames_extracted": [str(p) for p in extracted_frames],
        "final_video": str(final_video) if final_video else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ClipForge storyboard & assembly pipeline.")
    parser.add_argument("storyboard", help="Path to storyboard JSON file")
    parser.add_argument("--output-dir", default="build", help="Directory for generated outputs")
    args = parser.parse_args()

    result = run_pipeline(args.storyboard, args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
