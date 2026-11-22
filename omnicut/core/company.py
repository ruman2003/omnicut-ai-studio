"""
OmniCut AI Company Master Orchestration Engine.
Coordinates the 15 specialized departments into a self-governing viral production studio:
1. Executive Oversight (AI CEO Supervisor)
2. Talent & HR (Autonomous Hire & Fire Department)
3. Communication & Secret Portal (Agent Khushi)
4. Multi-Genre Discovery & Scavenger (55% IN / 45% INT)
5. Rights & Fair-Use Policy Verification
6. Narrative Story & Hook Construction (3-Beat Retention Arc)
7. Optical Computer Vision Motion Tracking
8. Kinetic Subtitle & Typography (libass Karaoke)
9. Sound Design, Loudness Normalization & Ducking (EBU R128)
10. Visual Effects & Story Cards
11. Master Render Assembly Engine (FFmpeg libx264/AAC)
12. Quality Control Gatekeeper (Strict 1080x1920)
13. Distribution & Meta Instagram Publishing
14. Idempotency & Multi-Worker Deduplication (SQLite WAL)
15. Post-Publishing Analytics & Viral Feedback Learning Loop
"""
from typing import Dict, Any, Optional
from pathlib import Path
import time
import subprocess
import json
import uuid

from omnicut.config import config
from omnicut.core.registry import CreatorRegistry, CreatorProfile
from omnicut.core.talent_hr import TalentHRDepartment
from omnicut.core.khushi_mailer import KhushiMailer
from omnicut.core.analytics_feedback import AnalyticsFeedbackDepartment
from omnicut.core.ceo import OmniCutCEO
from omnicut.intelligence.scavenger import ViralScavenger, CandidateMoment
from omnicut.intelligence.media_ingest import MediaIngestWorker
from omnicut.cloud.supabase_sync import HybridLedger
from omnicut.intelligence.story_engine import StoryEngine, StoryArc
from omnicut.intelligence.speech_subtitles import SubtitleEngine
from omnicut.editor.engine import OmniEditorEngine
from omnicut.editor.qc import QualityController
from omnicut.distribution.instagram import InstagramPublisher

class OmniCutCompany:
    """The 15-department autonomous production studio."""
    
    def __init__(self, target_w: int = 1080, target_h: int = 1920):
        self.w = target_w
        self.h = target_h
        config.ensure_directories()

        self.ceo = OmniCutCEO(target_w=self.w, target_h=self.h)
        self.registry = self.ceo.registry
        self.ledger = self.ceo.ledger
        self.hr = self.ceo.hr
        self.khushi = self.ceo.khushi
        self.scavenger = self.ceo.scavenger
        self.ingest = MediaIngestWorker()
        self.story_engine = self.ceo.story_engine
        self.subtitle_engine = self.ceo.subtitle_engine
        self.editor = self.ceo.editor
        self.qc = self.ceo.qc
        self.publisher = self.ceo.publisher
        self.analytics = self.ceo.analytics

    def process_cycle(
        self,
        event: Optional[Dict[str, Any]] = None,
        auto_scavenge: bool = False,
        auto_publish: bool = True
    ) -> Dict[str, Any]:
        """
        Executes one full autonomous cycle:
        Acquire Event -> Ingest -> Story Arc -> Tracking & Render -> QC -> Publish -> Record.
        """
        # 1. Acquire leased event or check if auto_scavenge is enabled
        if not event:
            event = self.ledger.acquire_next_event(worker_id="omnicut_worker_1", lease_seconds=config.worker_lease_seconds)

        if not event and not auto_scavenge:
            creator = self.registry.select_next_creator(indian_weight=config.target_indian_ratio)
            return {
                "status": "QUEUE_EMPTY",
                "recommended_creator": creator.creator_id,
                "message": f"Queue idle. Next scheduled creator category: {creator.channel_name} ({creator.region})"
            }

        # If auto_scavenge and no event, generate real candidate
        if not event and auto_scavenge:
            creator = self.registry.select_next_creator(indian_weight=config.target_indian_ratio)
            event_id = f"auto_{creator.creator_id}_{int(time.time())}"
            headline = f"INSANE {creator.channel_name.upper()} MOMENT!"
            start_sec = 10.0
            end_sec = 35.0
            payoff_sec = 25.0
            # Test public stream or sample footage
            stream_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            creator_id = creator.creator_id
        else:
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
            if event:
                self.ledger.update_event_status(event_id, "SKIPPED_DUPLICATE")
            return {"status": "SKIPPED", "reason": "Already published on Instagram", "event_id": event_id}

        # 3. Construct Narrative Story Arc
        story_arc = self.story_engine.construct_arc(
            clip_duration=duration,
            payoff_sec=max(3.0, payoff_sec - start_sec),
            hook_title=headline
        )
        if not story_arc.is_valid:
            if event:
                self.ledger.update_event_status(event_id, "FAILED_INVALID_STORY")
            return {"status": "FAILED", "reason": story_arc.validation_error, "event_id": event_id}

        # 4. Ingest Genuine Media Asset
        creator_profile = self.registry.get_creator(creator_id)
        layout = creator_profile.recommended_layout if creator_profile else "track"
        facecam_box = creator_profile.facecam_region if creator_profile else None

        source_media_path = Path(stream_url) if stream_url and Path(stream_url).is_file() else None

        if not source_media_path and stream_url.startswith("http"):
            try:
                ingest_output = config.media_dir / f"ingest_{event_id[:8]}.mp4"
                source_media_path = self.ingest.download_slice(
                    video_url=stream_url,
                    start_sec=start_sec,
                    duration_sec=duration,
                    output_path=ingest_output
                )
            except Exception as ie:
                return {"status": "FAILED_INGEST", "error": str(ie), "event_id": event_id}

        if not source_media_path or not source_media_path.is_file():
            return {
                "status": "READY_FOR_INGEST",
                "event_id": event_id,
                "stream_url": stream_url,
                "story_arc": story_arc
            }

        # 5. Render Video with Optical Tracking & Story Effects
        output_filename = f"reel_{event_id[:8]}.mp4"
        output_path = config.renders_dir / output_filename
        try:
            receipt = self.editor.render_reel(
                source_path=source_media_path,
                start_sec=0.0 if source_media_path != Path(stream_url) else start_sec,
                end_sec=duration if source_media_path != Path(stream_url) else end_sec,
                output_path=output_path,
                story_arc=story_arc,
                layout=layout,
                facecam_box=facecam_box
            )
            if event:
                self.ledger.update_event_status(event_id, "RENDERED", output_path=str(output_path))
        except Exception as e:
            if event:
                self.ledger.update_event_status(event_id, "FAILED_RENDER")
            return {"status": "ERROR", "error": str(e), "event_id": event_id}

        # 6. Quality Control Gatekeeper
        qc_res = self.qc.inspect(output_path, expected_duration=duration)
        if not qc_res["passed"]:
            return {"status": "FAILED_QC", "issues": qc_res["issues"], "event_id": event_id}

        # 7. Distribution & Instagram Publishing
        if auto_publish and self.publisher.is_configured:
            try:
                caption = (
                    f"{headline}\n\n"
                    f"🔥 Best moments from {creator_profile.channel_name if creator_profile else creator_id}!\n"
                    f"#viral #reels #trending #{creator_id} #fyp"
                )
                pub_result = self.publisher.publish_reel(video_source=output_path, caption=caption)
                permalink = pub_result.get("permalink")
                media_id = pub_result.get("media_id")

                if event:
                    self.ledger.update_event_status(event_id, "PUBLISHED", output_path=str(output_path))

                # Notify via Agent Khushi
                self.khushi.send_notification(
                    recipient="administrator@omnicut.studio",
                    topic=f"Published Reel: {headline[:30]}",
                    content=(
                        f"Autonomous Reel published successfully to Instagram!\n"
                        f"Media ID: {media_id}\n"
                        f"Live Link: {permalink}\n"
                        f"Creator: {creator_id}\n"
                    ),
                    urgency="NORMAL",
                    trigger_desktop_alert=True
                )

                return {
                    "status": "SUCCESS_PUBLISHED",
                    "event_id": event_id,
                    "permalink": permalink,
                    "media_id": media_id,
                    "output_path": str(output_path),
                    "receipt": receipt
                }
            except Exception as pe:
                return {
                    "status": "FAILED_PUBLISH",
                    "error": str(pe),
                    "output_path": str(output_path),
                    "receipt": receipt
                }

        return {
            "status": "SUCCESS_RENDERED",
            "event_id": event_id,
            "output_path": str(output_path),
            "receipt": receipt
        }
