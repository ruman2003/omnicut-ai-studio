"""
Three-Beat Narrative Story Engine (Hook -> Tension -> Payoff).
Enforces retention science on vertical short-form video:
1. Setup/Hook (0-3s): Immediate visual & conceptual curiosity.
2. Tension/Escalation (3s - Peak): Pacing acceleration & rising stakes.
3. Payoff/Climax (Peak - End): The punchline, stunt, or emotional resolution.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import math

@dataclass
class StoryBeat:
    beat_type: str        # 'setup', 'tension', 'payoff', 'aftermath'
    start_sec: float
    end_sec: float
    label: str
    zoom_level: float = 1.0       # 1.0 = normal, 1.15 = tension push, 1.25 = payoff punch
    speed_factor: float = 1.0     # 1.0 = standard, 1.1 = rapid escalation
    sfx_stinger: Optional[str] = None # 'whoosh', 'riser', 'impact', 'record_scratch'

@dataclass
class StoryArc:
    total_duration: float
    beats: List[StoryBeat]
    hook_title: str
    payoff_moment_sec: float
    is_valid: bool = False
    validation_error: Optional[str] = None


class StoryEngine:
    def __init__(self, min_duration: float = 12.0, max_duration: float = 65.0):
        self.min_duration = min_duration
        self.max_duration = max_duration

    def construct_arc(
        self,
        clip_duration: float,
        payoff_sec: float,
        hook_title: str,
        climax_label: str = "THE PAYOFF",
        setup_duration: float = 3.0
    ) -> StoryArc:
        """Constructs and validates the chronological story beats."""
        if not (self.min_duration <= clip_duration <= self.max_duration):
            return StoryArc(
                total_duration=clip_duration,
                beats=[],
                hook_title=hook_title,
                payoff_moment_sec=payoff_sec,
                is_valid=False,
                validation_error=f"Clip duration {clip_duration:.1f}s outside bounds [{self.min_duration}..{self.max_duration}]"
            )

        if not (setup_duration <= payoff_sec <= clip_duration - 2.0):
            return StoryArc(
                total_duration=clip_duration,
                beats=[],
                hook_title=hook_title,
                payoff_moment_sec=payoff_sec,
                is_valid=False,
                validation_error=f"Payoff timestamp {payoff_sec:.1f}s must allow room for setup and aftermath."
            )

        beats: List[StoryBeat] = []

        # 1. Setup / Hook Beat (0 to 3s)
        beats.append(StoryBeat(
            beat_type="setup",
            start_sec=0.0,
            end_sec=setup_duration,
            label=hook_title,
            zoom_level=1.05,
            speed_factor=1.0,
            sfx_stinger="whoosh"
        ))

        # 2. Tension / Escalation Beat (3s to payoff)
        beats.append(StoryBeat(
            beat_type="tension",
            start_sec=setup_duration,
            end_sec=payoff_sec,
            label="WATCH WHAT HAPPENS NEXT...",
            zoom_level=1.12,
            speed_factor=1.02,
            sfx_stinger="riser"
        ))

        # 3. Payoff Beat (payoff to end)
        beats.append(StoryBeat(
            beat_type="payoff",
            start_sec=payoff_sec,
            end_sec=clip_duration,
            label=climax_label,
            zoom_level=1.22, # Punch-in zoom
            speed_factor=1.0,
            sfx_stinger="impact"
        ))

        return StoryArc(
            total_duration=clip_duration,
            beats=beats,
            hook_title=hook_title,
            payoff_moment_sec=payoff_sec,
            is_valid=True
        )
