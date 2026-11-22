import tempfile
from pathlib import Path
from omnicut.core.talent_hr import TalentHRDepartment

def test_hr_roster_seeding_and_summary():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        roster_file = Path(td) / "roster.json"
        hr = TalentHRDepartment(roster_path=roster_file)
        summary = hr.list_roster_summary()

        assert summary["hired_count"] >= 5
        assert summary["average_staff_quality_score"] >= 95.0
        assert summary["interns_count"] == 0

def test_hr_intern_hire_and_fire():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        roster_file = Path(td) / "roster.json"
        hr = TalentHRDepartment(roster_path=roster_file)

        # 1. Enroll high-performing intern
        hr.enroll_intern(
            agent_id="experimental_ducking_v2",
            department="Sound Design",
            role_title="AI Dynamic Ducking Intern",
            skill_category="sound",
            version="2.0.0-beta"
        )
        assert hr.roster["experimental_ducking_v2"].status == "INTERNSHIP"

        # 2. Benchmark evaluation -> Passes (95.0)
        res_pass = hr.evaluate_intern("experimental_ducking_v2", [94.0, 96.0, 95.0])
        assert res_pass["decision"] == "PROMOTED_AND_HIRED"
        assert res_pass["status"] == "HIRED"

        # 3. Enroll low-performing intern
        hr.enroll_intern(
            agent_id="lazy_caption_v0",
            department="Typography",
            role_title="Underperforming Subtitle Intern",
            skill_category="typography",
            version="0.1.0"
        )
        res_fail = hr.evaluate_intern("lazy_caption_v0", [65.0, 70.0, 72.0])
        assert res_fail["decision"] == "FIRED"
        assert res_fail["status"] == "FIRED"
        assert "failed to meet 90.0%" in res_fail["reason"]
