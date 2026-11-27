import pytest

from src.storyboard import Shot, Storyboard


def test_build_shot_prompts_continuity():
    board = Storyboard(
        title="Test Flow",
        aspect_ratio="9:16",
        resolution=(1080, 1920),
        character_profile={
            "subject": "Creator at desk",
            "wardrobe": "Black hoodie",
            "continuity_rules": "Natural window lighting",
        },
        shots=[
            Shot(id="s1", duration_sec=5, camera="Close-up", action="Opens box"),
            Shot(id="s2", duration_sec=6, camera="Medium shot", action="Explains feature"),
        ],
    )

    prompts = board.build_shot_prompts()
    assert len(prompts) == 2
    assert "initial lighting" in prompts[0]["prompt"].lower()
    assert "final frame of the previous shot" in prompts[1]["prompt"].lower()


def test_invalid_shot_duration_raises():
    with pytest.raises(ValueError):
        Shot(id="bad", duration_sec=0, camera="Static", action="None")
