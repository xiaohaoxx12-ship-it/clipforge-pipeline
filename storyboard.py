from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Shot:
    id: str
    duration_sec: float
    camera: str
    action: str
    clip_path: str | None = None

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Shot id cannot be empty.")
        if self.duration_sec <= 0:
            raise ValueError(f"Shot '{self.id}' duration_sec must be positive.")


@dataclass
class Storyboard:
    title: str
    aspect_ratio: str
    resolution: tuple[int, int]
    character_profile: dict[str, Any]
    shots: list[Shot] = field(default_factory=list)
    voiceover_path: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Storyboard:
        raw_res = data.get("resolution", [1080, 1920])
        if not isinstance(raw_res, list) or len(raw_res) != 2:
            raise ValueError("resolution must be a [width, height] list.")
        width, height = int(raw_res[0]), int(raw_res[1])
        if width <= 0 or height <= 0:
            raise ValueError("resolution dimensions must be positive integers.")

        shots = [
            Shot(
                id=str(item["id"]),
                duration_sec=float(item["duration_sec"]),
                camera=str(item.get("camera", "")),
                action=str(item.get("action", "")),
                clip_path=item.get("clip_path"),
            )
            for item in data.get("shots", [])
        ]

        return cls(
            title=str(data.get("title", "Untitled Storyboard")),
            aspect_ratio=str(data.get("aspect_ratio", "9:16")),
            resolution=(width, height),
            character_profile=dict(data.get("character_profile", {})),
            shots=shots,
            voiceover_path=data.get("voiceover_path"),
        )

    @classmethod
    def from_json_file(cls, path: str | Path) -> Storyboard:
        content = Path(path).read_text(encoding="utf-8")
        return cls.from_dict(json.loads(content))

    def build_shot_prompts(self) -> list[dict[str, Any]]:
        subject = self.character_profile.get("subject", "Main subject")
        wardrobe = self.character_profile.get("wardrobe", "Consistent outfit")
        rules = self.character_profile.get("continuity_rules", "")

        prompts: list[dict[str, Any]] = []
        for index, shot in enumerate(self.shots):
            continuity_note = (
                "Start from the final frame of the previous shot; preserve lighting and look."
                if index > 0
                else "Establish initial lighting, framing, and subject appearance."
            )
            parts = [
                f"Subject: {subject}.",
                f"Wardrobe: {wardrobe}.",
                f"Action: {shot.action}.",
                f"Camera: {shot.camera}.",
                f"Continuity: {continuity_note}",
            ]
            if rules:
                parts.append(f"Style notes: {rules}.")

            prompts.append(
                {
                    "shot_id": shot.id,
                    "duration_sec": shot.duration_sec,
                    "prompt": " ".join(parts),
                }
            )
        return prompts
