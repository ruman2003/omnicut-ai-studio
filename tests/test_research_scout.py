import tempfile
from pathlib import Path
from omnicut.core.research_scout import ResearchScout
from omnicut.core.talent_hr import TalentHRDepartment

def test_research_scout_github_discoveries():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        log_file = Path(td) / "scout.jsonl"
        scout = ResearchScout(log_path=log_file)

        findings = scout.scout_github_innovations("video clipping shorts")
        assert len(findings) >= 3
        # Check that top curated projects are discovered
        names = [f.name for f in findings]
        assert any("AI-Youtube-Shorts-Generator" in n for n in names)
        assert any("ClipsAI" in n for n in names)
        assert any("WhisperX" in n for n in names)

def test_research_scout_frontier_models():
    scout = ResearchScout()
    models = scout.scout_frontier_reasoning_models()

    assert len(models) >= 3
    model_names = [m.name for m in models]
    # Verify Kimi K1.5, DeepSeek-R1, and Qwen 2.5 are covered
    assert any("Kimi K1.5" in n for n in model_names)
    assert any("DeepSeek-R1" in n for n in model_names)
    assert any("Qwen 2.5" in n for n in model_names)

def test_research_scout_feed_to_hr():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        roster_file = Path(td) / "roster.json"
        hr = TalentHRDepartment(roster_path=roster_file)
        scout = ResearchScout(log_path=Path(td) / "scout.jsonl")

        initial_count = len(hr.roster)
        enrolled = scout.feed_findings_to_hr(hr, min_confidence=95.0)

        assert len(enrolled) >= 2
        assert len(hr.roster) > initial_count
        # Verify enrolled candidates entered as INTERNSHIP
        for item in enrolled:
            agent = hr.roster[item["agent_id"]]
            assert agent.status == "INTERNSHIP"
