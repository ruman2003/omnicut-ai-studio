from pathlib import Path
import tempfile
from omnicut.intelligence.speech_subtitles import SubtitleEngine, format_ass_timestamp

def test_ass_timestamp_formatting():
    assert format_ass_timestamp(0.0) == "0:00:00.00"
    assert format_ass_timestamp(65.45) == "0:01:05.45"

def test_subtitle_generation():
    engine = SubtitleEngine(width=1080, height=1920)
    words = [
        {"word": "CARRY", "start": 0.0, "end": 0.5},
        {"word": "BHAI", "start": 0.5, "end": 0.9},
        {"word": "NE", "start": 0.9, "end": 1.2},
        {"word": "KARDIA", "start": 1.2, "end": 1.8}
    ]
    with tempfile.TemporaryDirectory() as td:
        out_ass = Path(td) / "test.ass"
        res = engine.generate_animated_ass(words, out_ass)
        assert res.is_file()
        content = res.read_text(encoding="utf-8")
        assert "[Script Info]" in content
        assert "Style: Default" in content
        assert "Dialogue:" in content
        assert r"\fscx115\fscy115" in content # Word pop animation tag
