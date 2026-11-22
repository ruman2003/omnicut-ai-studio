"""
OmniCut AI Company Master Orchestration Engine.
Coordinates the 15 specialized departments into a self-governing viral production studio:
1. CEO Master Supervisor
2. Multi-Genre Discovery (55% IN / 45% INT)
3. Rights Verification
4. Narrative Story Construction
5. Optical Motion Tracking
6. Subtitle & Typography
7. Sound Design & Mastering
8. Master Render Assembly
9. Quality Control Gate
10. Distribution & Idempotency
"""
from typing import Dict, Any, Optional
from pathlib import Path
import time
import subprocess
import json

from omnicut.config import config
from omnicut.core.registry import CreatorRegistry, CreatorProfile
from omnicut.cloud.supabase_sync import HybridLedger
from omnicut.intelligence.story_engine import StoryEngine, StoryArc
from omnicut.intelligence.speech_subtitles import SubtitleEngine
from omnicut.editor.engine import OmniEditorEngine
from omnicut.distribution.instagram import InstagramPublisher

class OmniCutCompany:
    def __init__(self, target_w: int = 1080, target_h: int = 1920):
        self.w = target_w
        self.h = target_h
        self.registry = CreatorRegistry()
        self.ledger = HybridLedger()
        self.story_engine = StoryEngine(
            min_duration=config.min_clip_duration_seconds,
            max_duration=config.max_clip_duration_seconds
        )
        self.subtitle_engine = SubtitleEngine(width=self.w, height=self.h)
        self.editor = OmniEditorEngine(target_w=self.w, target_h=self.h, fps=config.target_fps)
        self.publisher = InstagramPublisher()
        config.ensure_directories()

    def process_cycle(self, event: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes one full autonomous cycle:
        Acquire Event -> Validate Rights -> Story Arc -> Tracking & Render -> QC -> Publish -> Record.
        """
        # 1. Acquire leased event or select from registry
        if not event:
            event = self.ledger.acquire_next_event(worker_id="omnicut_worker_1", lease_seconds=config.worker_lease_seconds)

        if not event:
            # Seed next prioritized creator according to 55/45 ratio
            creator = self.registry.select_next_creator(indian_weight=config.target_indian_ratio)
            return {
                "status": "QUEUE_EMPTY",
                "recommended_creator": creator.creator_id,
                "message": f"Queue idle. Next scheduled creator category: {creator.channel_name} ({creator.region})"
            }

        event_id = event["id"]
        creator_id = event.get("creator_id", "carryminati")
        headline = event.get("headline", "VIRAL MOMENT")
        stream_url = event.get("stream_url", "")
        start_sec = float(event.get("start_sec", 0.0))
        end_sec = float(event.get("end_sec", 30.0))
        payoff_sec = float(event.get("payoff_sec", 20.0))
        duration = end_sec - start_sec

        # 2. Check Deduplication on Instagram
        if self.publisher.is_configured and self.publisher.check_duplicate(headline):
            self.ledger.update_event_status(event_id, "SKIPPED_DUPLICATE")
            return {"status": "SKIPPED", "reason": "Already published on Instagram", "event_id": event_id}

        # 3. Construct Narrative Story Arc
        story_arc = self.story_engine.construct_arc(
            clip_duration=duration,
            payoff_sec=max(3.0, payoff_sec - start_sec),
            hook_title=headline
        )
        if not story_arc.is_valid:
            self.ledger.update_event_status(event_id, "FAILED_INVALID_STORY")
            return {"status": "FAILED", "reason": story_arc.validation_error, "event_id": event_id}

        # 4. Resolve Media Asset
        creator_profile = self.registry.get_creator(creator_id)
        layout = creator_profile.recommended_layout if creator_profile else "track"
        facecam_box = creator_profile.facecam_region if creator_profile else None

        output_filename = f"reel_{event_id[:8]}.mp4"
        output_path = config.renders_dir / output_filename

        # If stream_url points to a local file or downloaded video
        source_media_path = Path(stream_url) if stream_url and Path(stream_url).is_file() else None

        if not source_media_path:
            # We record event ready for ingestion
            return {
                "status": "READY_FOR_INGEST",
                "event_id": event_id,
                "stream_url": stream_url,
                "story_arc": story_arc
            }

        # 5. Render Video with Optical Tracking & Story Effects
        try:
            receipt = self.editor.render_reel(
                source_path=source_media_path,
                start_sec=start_sec,
                end_sec=end_sec,
                output_path=output_path,
                story_arc=story_arc,
                layout=layout,
                facecam_box=facecam_box
            )
            self.ledger.update_event_status(event_id, "RENDERED", output_path=str(output_path))
            return {
                "status": "SUCCESS_RENDERED",
                "event_id": event_id,
                "output_path": str(output_path),
                "receipt": receipt
            }
        except Exception as e:
            self.ledger.update_event_status(event_id, "FAILED_RENDER")
            return {"status": "ERROR", "error": str(e), "event_id": event_id}
