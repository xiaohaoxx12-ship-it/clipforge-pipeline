# ClipForge Pipeline

A modular Python utility toolkit for structuring multi-shot short-form and UGC video storyboards, maintaining visual continuity notes across consecutive clips, extracting last frames for continuity workflows, and assembling final vertical/horizontal videos using `ffmpeg`.

## Features
- **Storyboard & Shot Validation:** Structure multi-shot scripts with durations, camera notes, lighting, and continuity anchors.
- **Continuity Prompt Builder:** Generate consistent shot prompts that carry forward subject, wardrobe, lighting, and environment details.
- **Frame & Video Assembly (`ffmpeg`):** Extract final frames from rendered clips, normalize resolution/aspect ratio (e.g., `1080x1920` for 9:16), concatenate clips, and mix optional voiceover/audio tracks.

## Requirements
- Python 3.9+
- `ffmpeg` and `ffprobe` installed and available on your system `PATH`

## Quick Start
```bash
pip install -r requirements.txt
python -m src.pipeline examples/sample_storyboard.json --output-dir build/
```

## Running Tests
```bash
pytest
```
