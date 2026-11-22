import tempfile
from pathlib import Path
from omnicut.core.ceo import OmniCutCEO

def test_ceo_briefing_and_health():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        ceo = OmniCutCEO()
        ceo.hr.roster_path = Path(td) / "hr.json"
        ceo.hr._load_or_seed_roster()

        briefing = ceo.generate_executive_briefing()
        assert "OmniCut AI Studio" in briefing.company_name
        assert briefing.ceo_status == "OPERATIONAL_ACTIVE"
        assert briefing.system_health_score >= 90.0
        assert briefing.daily_quota == 10
        assert "IN" in briefing.regional_split
        assert "INT" in briefing.regional_split

def test_ceo_executive_cycle_simulation():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        ceo = OmniCutCEO()
        ceo.hr.roster_path = Path(td) / "hr.json"
        ceo.hr._load_or_seed_roster()
        ceo.ledger.db_path = Path(td) / "omnicut.db"
        ceo.ledger._init_sqlite()

        # Run simulated executive cycle
        result = ceo.execute_executive_cycle(simulate_upload=True)

        assert result["status"] == "CYCLE_COMPLETED"
        assert "audit_log" in result
        assert len(result["audit_log"]) >= 5
        assert any("Acquired candidate" in log for log in result["audit_log"])
        assert any("StoryEngine" in log for log in result["audit_log"])
        assert any("simulated" in log.lower() for log in result["audit_log"])
        assert result["briefing"].published_today >= 1
