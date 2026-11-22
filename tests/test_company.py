from omnicut.core.company import OmniCutCompany
from omnicut.core.registry import CreatorRegistry
import tempfile
from pathlib import Path
import gc

def test_company_registry_ratios():
    reg = CreatorRegistry()
    in_creators = reg.list_creators_by_region("IN")
    int_creators = reg.list_creators_by_region("INT")
    
    assert len(in_creators) >= 3
    assert len(int_creators) >= 3
    assert any(c.creator_id == "carryminati" for c in in_creators)
    assert any(c.creator_id == "indias_got_latent" for c in in_creators)
    assert any(c.creator_id == "ishowspeed" for c in int_creators)
    assert any(c.creator_id == "mrbeast" for c in int_creators)

def test_company_process_cycle_idle():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        company = OmniCutCompany()
        company.ledger.db_path = Path(td) / "test.db"
        company.ledger._init_sqlite()
        
        # Idle queue returns empty status with recommended creator
        res = company.process_cycle()
        assert res["status"] == "QUEUE_EMPTY"
        assert "recommended_creator" in res
        
        del company
        gc.collect()
