"""
OmniCut Master Video Editorial Engine.
Assembles vertical short-form video (1080x1920 or 540x960) with:
- Dual-layer camera/facecam layout, dynamic optical tracking crop, or wide overview
- Dynamic punch-in zoom on climax / payoff
- Word-by-word animated ASS subtitle burning
- Translucent story cards for narrative hooks
- Audio mastering and music mixing
- Machine QC verification and SHA-256 receipt generation
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
import subprocess
import tempfile
import hashlib
import json

from omnicut.intelligence.optical_tracker import OpticalTracker
from omnicut.intelligence.story_engine import StoryArc, StoryEngine
from omnicut.intelligence.sound_designer import SoundDesigner
from omnicut.editor.cards import StoryCardGenerator
from omnicut.editor.qc import QualityController

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class OmniEditorEngine:
    def __init__(self, target_w: int = 1080, target_h: int = 1920, fps: int = 30):
        self.w = target_w
        self.h = target_h
        self.fps = fps
        self.tracker = OpticalTracker()
        self.card_gen = StoryCardGenerator(width=self.w, height=self.h)
        self.sound_designer = SoundDesigner()
        self.qc = QualityController(target_w=self.w, target_h=self.h)

    def render_reel(
        self,
        source_path: Path,
        start_sec: float,
        end_sec: float,
        output_path: Path,
        story_arc: StoryArc,
        layout: str = "track", # "track", "camera", "overview"
        facecam_box: Optional[List[float]] = None, # [x, y, w, h] normalized
        subtitles_ass_path: Optional[Path] = None,
        bg_music_path: Optional[Path] = None,
        crf: int = 20
    ) -> Dict[str, Any]:
        """Renders complete 0.001% edited vertical reel."""
        duration = end_sec - start_sec
        if duration <= 0:
            raise ValueError("Clip duration must be positive")

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="omnicut_render_") as td:
            temp_dir = Path(td)
            
            # 1. Video Filtergraph Construction
            vf_parts: List[str] = []

            if layout == "camera" and facecam_box:
                # Dual-layer: Facecam cropped on top 32%, Stage/Gameplay bottom 68%
                fx, fy, fw, fh = facecam_box
                cam_h = int(self.h * 0.32)
                game_h = self.h - cam_h
                vf_parts.append(
                    f"[0:v]split=2[cam_in][game_in];"
                    f"[cam_in]crop=iw*{fw:.4f}:ih*{fh:.4f}:iw*{fx:.4f}:ih*{fy:.4f},"
                    f"scale={self.w}:{cam_h}:force_original_aspect_ratio=decrease,pad={self.w}:{cam_h}:(ow-iw)/2:(oh-ih)/2,setsar=1[cam];"
                    f"[game_in]scale={self.w}:{game_h}:force_original_aspect_ratio=increase,"
                    f"crop={self.w}:{game_h}:(in_w-out_w)/2:(in_h-out_h)/2,setsar=1[game];"
                    f"[cam][game]vstack[vbase]"
                )
            else:
                # Dynamic optical tracking crop
                anchors = self.tracker.compute_trajectory(source_path, start_sec, duration)
                crop_expr = self.tracker.build_ffmpeg_crop_filter(anchors, self.w, self.h)
                vf_parts.append(f"[0:v]{crop_expr}[vbase]")

            # Climax Punch-In Zoom Effect (payoff moment)
            payoff_rel = max(0.0, story_arc.payoff_moment_sec - start_sec)
            zoom_filter = (
                f"[vbase]zoompan=z='if(between(it,{payoff_rel:.2f},{payoff_rel + 3.5:.2f}),1.18,1.0)':"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={self.w}x{self.h}:fps={self.fps}[vzoomed]"
            )
            vf_parts.append(zoom_filter)

            # Generate Hook & Payoff Story Cards
            card_png = temp_dir / "hook_card.png"
            self.card_gen.create_card(
                title=story_arc.hook_title,
                subtitle="VIRAL MOMENT",
                beat_type="setup",
                output_path=card_png
            )
            # Overlay story card for the first 2.8 seconds
            vf_parts.append(
                f"[vzoomed][1:v]overlay=0:0:enable='between(t,0,2.8)'[vcard]"
            )

            # Burn ASS Subtitles if provided
            if subtitles_ass_path and subtitles_ass_path.is_file():
                # Escape path for FFmpeg filter syntax
                ass_escaped = str(subtitles_ass_path).replace("\\", "/").replace(":", "\\:")
                vf_parts.append(f"[vcard]ass='{ass_escaped}'[vout]")
            else:
                vf_parts.append(f"[vcard]null[vout]")

            # 2. Audio Filtergraph Construction
            af_filter = self.sound_designer.build_audio_filtergraph(
                has_voice=True,
                bg_music_path=bg_music_path,
                payoff_sec=payoff_rel,
                music_gain=0.15,
                total_duration=duration
            )

            filter_complex = ";".join(vf_parts) + ";" + af_filter

            # 3. Assemble FFmpeg Command
            cmd = [
                "ffmpeg", "-nostdin", "-hide_banner", "-y", "-v", "error",
                "-ss", str(start_sec),
                "-t", str(duration),
                "-i", str(source_path),
                "-loop", "1", "-i", str(card_png)
            ]

            if bg_music_path and bg_music_path.is_file():
                cmd += ["-i", str(bg_music_path)]

            cmd += [
                "-filter_complex", filter_complex,
                "-map", "[vout]",
                "-map", "[aout]",
                "-t", str(duration),
                "-c:v", "libx264",
                "-threads", "2",
                "-preset", "veryfast",
                "-crf", str(crf),
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-ar", "48000",
                "-b:a", "160k",
                "-movflags", "+faststart",
                str(output_path)
            ]

            res = subprocess.run(cmd, capture_output=True, text=True, timeout=max(120, int(duration * 10)))
            if res.returncode != 0:
                raise RuntimeError(f"FFmpeg render failed: {res.stderr[:300]}")

            # 4. Post-Render Technical QC
            qc_report = self.qc.inspect(output_path, expected_duration=duration)
            if not qc_report["passed"]:
                raise RuntimeError(f"Render failed QC verification: {qc_report['issues']}")

            # 5. Integrity Receipt
            render_sha = file_sha256(output_path)
            receipt = {
                "output_file": str(output_path),
                "sha256": render_sha,
                "duration": duration,
                "resolution": [self.w, self.h],
                "layout": layout,
                "qc": qc_report,
                "hook_title": story_arc.hook_title,
                "payoff_sec": story_arc.payoff_moment_sec
            }
            receipt_path = output_path.with_suffix(".receipt.json")
            receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")

            return receipt
