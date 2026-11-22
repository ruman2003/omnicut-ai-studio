from omnicut.intelligence.story_engine import StoryEngine

def test_story_engine_valid_arc():
    engine = StoryEngine(min_duration=10.0, max_duration=65.0)
    arc = engine.construct_arc(
        clip_duration=30.0,
        payoff_sec=22.0,
        hook_title="CARRYMINATI GTA 6 CRAZY MOMENT"
    )
    assert arc.is_valid is True
    assert len(arc.beats) == 3
    assert arc.beats[0].beat_type == "setup"
    assert arc.beats[1].beat_type == "tension"
    assert arc.beats[2].beat_type == "payoff"
    assert arc.beats[2].zoom_level > 1.15

def test_story_engine_invalid_duration():
    engine = StoryEngine(min_duration=12.0, max_duration=60.0)
    arc = engine.construct_arc(
        clip_duration=5.0, # Too short
        payoff_sec=3.0,
        hook_title="TOO SHORT"
    )
    assert arc.is_valid is False
    assert "outside bounds" in arc.validation_error
