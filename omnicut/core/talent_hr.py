"""
OmniCut Talent & HR Department (Autonomous Hire & Fire Engine).
Inspired by the 0.01% Elite Corporate Principle:
Every agent, tool, editing prompt, and AI strategy must operate at the top 0.01% standard.

Lifecycle:
1. CANDIDATE: New model / prompt / algorithm proposed.
2. INTERNSHIP: Strategy evaluated on synthetic benchmark test suite (100 synthetic frames).
3. HIRED: Promoted to active production roster if benchmark score >= 90.0.
4. BENCHMARK_REVIEW: Periodic audit of active agents against fresh viral standards.
5. FIRED / RETIRED: Automatically deprecated and replaced if underperforming.
"""
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import json
from pathlib import Path

@dataclass
class EmployeeAgent:
    agent_id: str
    department: str
    role_title: str
    status: str              # 'INTERNSHIP', 'HIRED', 'PROBATION', 'FIRED'
    skill_category: str      # 'tracking', 'typography', 'sound', 'hook_crafting', 'qc'
    version: str
    benchmark_score: float   # 0.0 to 100.0
    evaluation_count: int = 0
    hire_date: Optional[str] = None
    fire_date: Optional[str] = None
    fire_reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class TalentHRDepartment:
    """Manages the continuous evaluation, hiring, and firing of studio agents."""
    
    def __init__(self, roster_path: Optional[Path] = None):
        self.roster_path = roster_path or Path("data/hr_roster.json")
        self.roster: Dict[str, EmployeeAgent] = {}
        self._load_or_seed_roster()

    def _load_or_seed_roster(self):
        if self.roster_path.is_file():
            try:
                data = json.loads(self.roster_path.read_text(encoding="utf-8"))
                for k, v in data.items():
                    self.roster[k] = EmployeeAgent(**v)
                return
            except Exception:
                pass

        # Seed initial top 0.01% founding roster
        initial_staff = [
            EmployeeAgent(
                agent_id="optical_tracker_yolo_v1",
                department="Computer Vision",
                role_title="Senior Optical Tracking Engineer",
                status="HIRED",
                skill_category="tracking",
                version="1.2.0",
                benchmark_score=96.5,
                hire_date=datetime.now(timezone.utc).isoformat(),
                metadata={"algorithm": "exponential_saliency_smoothing", "latency_ms": 4.2}
            ),
            EmployeeAgent(
                agent_id="karaoke_subtitle_ass_v1",
                department="Typography & Animation",
                role_title="Lead Kinetic Subtitle Specialist",
                status="HIRED",
                skill_category="typography",
                version="1.1.0",
                benchmark_score=97.0,
                hire_date=datetime.now(timezone.utc).isoformat(),
                metadata={"format": "ASS_libass", "color_palette": "yellow_cyan_white"}
            ),
            EmployeeAgent(
                agent_id="ebu_r128_sound_master_v1",
                department="Sound Design & Audio",
                role_title="Principal Mastering & Ducking Engineer",
                status="HIRED",
                skill_category="sound",
                version="1.0.5",
                benchmark_score=98.2,
                hire_date=datetime.now(timezone.utc).isoformat(),
                metadata={"target_lufs": -14.0, "true_peak_dbtp": -1.5}
            ),
            EmployeeAgent(
                agent_id="three_act_story_crafter_v1",
                department="Narrative Editorial",
                role_title="Creative Retention Director",
                status="HIRED",
                skill_category="hook_crafting",
                version="1.3.0",
                benchmark_score=95.8,
                hire_date=datetime.now(timezone.utc).isoformat(),
                metadata={"formula": "hook_0_3s_tension_payoff"}
            ),
            EmployeeAgent(
                agent_id="strict_gatekeeper_qc_v1",
                department="Quality Control",
                role_title="Chief Technical QC Inspector",
                status="HIRED",
                skill_category="qc",
                version="1.0.0",
                benchmark_score=99.1,
                hire_date=datetime.now(timezone.utc).isoformat(),
                metadata={"resolution": "1080x1920", "tolerance": 0.0001}
            ),
        ]
        for emp in initial_staff:
            self.roster[emp.agent_id] = emp
        self.save_roster()

    def save_roster(self):
        self.roster_path.parent.mkdir(parents=True, exist_ok=True)
        dump = {k: asdict(v) for k, v in self.roster.items()}
        self.roster_path.write_text(json.dumps(dump, indent=2), encoding="utf-8")

    def enroll_intern(
        self,
        agent_id: str,
        department: str,
        role_title: str,
        skill_category: str,
        version: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> EmployeeAgent:
        """Enrolls a candidate agent into an internship evaluation period."""
        intern = EmployeeAgent(
            agent_id=agent_id,
            department=department,
            role_title=role_title,
            status="INTERNSHIP",
            skill_category=skill_category,
            version=version,
            benchmark_score=0.0,
            evaluation_count=0,
            metadata=metadata or {}
        )
        self.roster[agent_id] = intern
        self.save_roster()
        return intern

    def evaluate_intern(self, agent_id: str, test_scores: List[float]) -> Dict[str, Any]:
        """
        Evaluates an intern's performance across test suites.
        Promotes to HIRED if score >= 90.0, otherwise fires the intern.
        """
        if agent_id not in self.roster:
            raise KeyError(f"Employee {agent_id} not found in HR roster.")

        emp = self.roster[agent_id]
        avg_score = sum(test_scores) / len(test_scores) if test_scores else 0.0
        emp.benchmark_score = round(avg_score, 2)
        emp.evaluation_count += len(test_scores)

        now_str = datetime.now(timezone.utc).isoformat()

        if avg_score >= 90.0:
            # Promote & Hire
            emp.status = "HIRED"
            emp.hire_date = now_str
            decision = "PROMOTED_AND_HIRED"
            reason = f"Passed 0.01% benchmark with excellence ({avg_score:.1f}% >= 90.0%)"
        else:
            # Underperformed: Fire
            emp.status = "FIRED"
            emp.fire_date = now_str
            emp.fire_reason = f"Benchmark score {avg_score:.1f}% failed to meet 90.0% cutoff."
            decision = "FIRED"
            reason = emp.fire_reason

        self.save_roster()
        return {
            "agent_id": agent_id,
            "decision": decision,
            "benchmark_score": avg_score,
            "status": emp.status,
            "reason": reason
        }

    def fire_underperformer(self, agent_id: str, reason: str) -> Dict[str, Any]:
        """Explicitly dismisses an underperforming or obsolete agent."""
        if agent_id not in self.roster:
            raise KeyError(f"Employee {agent_id} not found.")

        emp = self.roster[agent_id]
        emp.status = "FIRED"
        emp.fire_date = datetime.now(timezone.utc).isoformat()
        emp.fire_reason = reason
        self.save_roster()

        return {
            "agent_id": agent_id,
            "status": "FIRED",
            "fire_reason": reason,
            "fire_date": emp.fire_date
        }

    def get_active_agent(self, skill_category: str) -> Optional[EmployeeAgent]:
        """Finds the highest-scoring active HIRED agent for a given skill."""
        candidates = [
            emp for emp in self.roster.values()
            if emp.skill_category == skill_category and emp.status == "HIRED"
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda x: x.benchmark_score)

    def list_roster_summary(self) -> Dict[str, Any]:
        hired = [e for e in self.roster.values() if e.status == "HIRED"]
        interns = [e for e in self.roster.values() if e.status == "INTERNSHIP"]
        fired = [e for e in self.roster.values() if e.status == "FIRED"]
        avg_score = sum(e.benchmark_score for e in hired) / len(hired) if hired else 0.0

        return {
            "total_staff": len(self.roster),
            "hired_count": len(hired),
            "interns_count": len(interns),
            "fired_count": len(fired),
            "average_staff_quality_score": round(avg_score, 2),
            "hired_agents": [f"{e.role_title} ({e.agent_id}) - Score: {e.benchmark_score}%" for e in hired]
        }
