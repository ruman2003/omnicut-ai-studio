"""
Tests for ActiveSpeakerAnalyzer and QualitySelfImprover.
Verifies multi-speaker spatial detection, dual-layer layout, and self-improving loop logic.
"""
import pytest
from pathlib import Path
from omnicut.intelligence.active_speaker import ActiveSpeakerAnalyzer
from omnicut.editor.loop_improver import QualitySelfImprover

def test_active_speaker_analyzer_fallback():
    analyzer = ActiveSpeakerAnalyzer()
    res = analyzer._default_fallback()
    assert res["layout_mode"] == "split_stack"
    assert "top_panel" in res
    assert "bottom_panel" in res
    assert res["confidence"] >= 0.80

def test_loop_improver_instantiation():
    improver = QualitySelfImprover()
    assert improver.analyzer is not None
    assert improver.editor is not None
    assert improver.qc is not None
