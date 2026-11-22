"""
OmniCut Multi-Genre Viral Moment Scavenger.
Eliminates single-genre hardcoded bottlenecks (unlike early ViceCut prototypes).
Natively discovers and scores high-velocity moments across:
- Indian Viral: CarryMinati, India's Got Latent (Samay Raina), Tanmay Bhat, Mythpat
- International Viral: IShowSpeed, MrBeast, Kai Cenat
- Gaming & Culture: GTA VI, Live Esports, Viral Stunts

Calculates Viral Velocity Metric (VVM):
VVM = (Views / (Hours_Since_Upload + 2)^1.15) * Engagement_Multiplier
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import math
import re

@dataclass
class CandidateMoment:
    candidate_id: str
    creator_id: str
    channel_name: str
    region: str              # 'IN' or 'INT'
    category: str            # 'comedy', 'podcast_standup', 'stunt', 'gaming'
    title: str
    video_url: str
    duration_sec: float
    views: int
    hours_since_upload: float
    viral_velocity: float
    detected_peak_sec: float
    hook_recommendation: str
    tags: List[str] = field(default_factory=list)


class ViralScavenger:
    """Discovers, scores, and filters viral moments without restrictive keyword blockers."""

    def __init__(self, target_indian_ratio: float = 0.55):
        self.target_indian_ratio = target_indian_ratio
        self.min_viral_velocity = 50.0  # Cutoff score

    def calculate_velocity(self, views: int, hours_since_upload: float, like_count: int = 0) -> float:
        """
        Calculates viral momentum. Fast-growing recent videos score significantly higher.
        """
        decay_factor = math.pow(max(0.5, hours_since_upload + 2.0), 1.15)
        raw_velocity = views / decay_factor

        # Bonus multiplier for high engagement
        engagement_ratio = (like_count / max(1, views)) if views > 0 else 0.05
        multiplier = 1.0 + min(1.0, engagement_ratio * 10.0)

        return round(raw_velocity * multiplier, 2)

    def extract_punchline_timestamp(self, transcript_segments: List[Dict[str, Any]]) -> float:
        """
        Identifies punchlines or peak reactions from transcript energy or laughter indicators.
        """
        if not transcript_segments:
            return 18.0

        best_score = -1.0
        best_time = 15.0

        for seg in transcript_segments:
            text = seg.get("text", "").lower()
            start = float(seg.get("start", 0.0))
            score = 0.0

            # Laughter or reaction tokens
            if any(token in text for token in ["hahaha", "omg", "bhai", "kya", "bro", "whaaat", "no way"]):
                score += 30.0

            # High words per second indicates rapid banter / punchline
            dur = max(0.5, float(seg.get("duration", 1.0)))
            words = len(text.split())
            wps = words / dur
            if wps > 3.5:
                score += 20.0

            if score > best_score:
                best_score = score
                best_time = start

        return best_time

    def rank_candidates(self, candidates: List[CandidateMoment], balance_regions: bool = True) -> List[CandidateMoment]:
        """
        Ranks candidate moments by viral velocity while respecting the 55% Indian / 45% International target mix.
        """
        if not candidates:
            return []

        # Filter by minimum velocity
        valid = [c for c in candidates if c.viral_velocity >= self.min_viral_velocity]
        if not valid:
            valid = sorted(candidates, key=lambda x: x.viral_velocity, reverse=True)[:5]

        if not balance_regions:
            return sorted(valid, key=lambda x: x.viral_velocity, reverse=True)

        in_candidates = sorted([c for c in valid if c.region == "IN"], key=lambda x: x.viral_velocity, reverse=True)
        int_candidates = sorted([c for c in valid if c.region == "INT"], key=lambda x: x.viral_velocity, reverse=True)

        ranked: List[CandidateMoment] = []
        i, j = 0, 0
        total_needed = len(valid)

        # Interleave targeting 55% IN : 45% INT
        while len(ranked) < total_needed:
            # Check ratio
            current_in = sum(1 for r in ranked if r.region == "IN")
            current_total = len(ranked)
            in_ratio = (current_in / current_total) if current_total > 0 else 0.0

            if in_ratio < self.target_indian_ratio and i < len(in_candidates):
                ranked.append(in_candidates[i])
                i += 1
            elif j < len(int_candidates):
                ranked.append(int_candidates[j])
                j += 1
            elif i < len(in_candidates):
                ranked.append(in_candidates[i])
                i += 1
            else:
                break

        return ranked

    def generate_candidate_from_metadata(
        self,
        creator_id: str,
        channel_name: str,
        region: str,
        category: str,
        title: str,
        video_url: str,
        duration_sec: float,
        views: int,
        hours_ago: float,
        likes: int = 0,
        transcript: Optional[List[Dict[str, Any]]] = None
    ) -> CandidateMoment:
        """Helper to create and score a candidate video moment."""
        velocity = self.calculate_velocity(views, hours_ago, likes)
        peak_sec = self.extract_punchline_timestamp(transcript or [])
        
        # Clean title for hook recommendation
        clean_title = re.sub(r"[#@|].*", "", title).strip()
        hook = f"{clean_title.upper()[:40]}!" if clean_title else "MUST WATCH VIRAL MOMENT!"

        return CandidateMoment(
            candidate_id=f"cand_{creator_id}_{int(hours_ago)}h",
            creator_id=creator_id,
            channel_name=channel_name,
            region=region,
            category=category,
            title=title,
            video_url=video_url,
            duration_sec=duration_sec,
            views=views,
            hours_since_upload=hours_ago,
            viral_velocity=velocity,
            detected_peak_sec=peak_sec,
            hook_recommendation=hook,
            tags=[creator_id, region.lower(), category]
        )
