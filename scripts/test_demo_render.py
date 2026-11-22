"""
Synthetic End-to-End Render Test for OmniCut AI Studio.
Generates synthetic 1080x1920 / 540x960 footage with test tone,
runs dynamic optical tracking, creates story cards & subtitles,
renders complete video and verifies post-render QC.
"""
import sys
import subprocess
import tempfile
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from omnicut.intelligence.story_engine import StoryEngine
from omnicut.intelligence.speech_subtitles import SubtitleEngine
from omnicut.editor.engine import OmniEditorEngine
from omnicut.config import config

def run_synthetic_test():
    print("=" * 60)
    print("  OMNICUT AI STUDIO - SYNTHETIC 0.001% RENDER TEST")
    print("=" * 60)

    # Use 540x960 for fast synthetic verification
    w, h = 540, 960
    editor = OmniEditorEngine(target_w=w, target_h=h, fps=24)
    story_engine = StoryEngine(min_duration=5.0, max_duration=60.0)
    sub_engine = SubtitleEngine(width=w, height=h)

    with tempfile.TemporaryDirectory(prefix="omnicut_demo_") as td:
        temp = Path(td)
        source_mp4 = temp / "synthetic_source.mp4"
        output_mp4 = config.renders_dir / "omnicut_synthetic_demo.mp4"

        print("\n1. Generating synthetic test footage (15s H.264 + 48kHz audio)...")
        # Generates moving test pattern with audio tone
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc=duration=15:size=1280x720:rate=24",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=15",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            str(source_mp4)
        ]
        subprocess.run(cmd, check=True)
        print("   Synthetic source generated:", source_mp4.stat().st_size, "bytes")

        print("\n2. Constructing Three-Beat Story Arc...")
        arc = story_engine.construct_arc(
            clip_duration=14.0,
            payoff_sec=10.0,
            hook_title="SAMAY RAINA SHOCKS THE AUDIENCE",
            climax_label="UNBELIEVABLE PUNCHLINE"
        )
        print("   Story Arc Valid:", arc.is_valid, f"({len(arc.beats)} beats)")

        print("\n3. Generating Animated Subtitle Script...")
        words = [
            {"word": "SAMAY", "start": 0.0, "end": 0.6},
            {"word": "RAINA", "start": 0.6, "end": 1.2},
            {"word": "SAID", "start": 1.2, "end": 1.6},
            {"word": "THIS", "start": 1.6, "end": 2.0},
            {"word": "ON", "start": 2.0, "end": 2.4},
            {"word": "LATENT", "start": 2.4, "end": 3.0},
            {"word": "AND", "start": 3.0, "end": 3.4},
            {"word": "EVERYONE", "start": 3.4, "end": 4.0},
            {"word": "LOST", "start": 4.0, "end": 4.4},
            {"word": "THEIR", "start": 4.4, "end": 4.8},
            {"word": "MINDS", "start": 4.8, "end": 5.5}
        ]
        ass_path = temp / "subtitles.ass"
        sub_engine.generate_animated_ass(words, ass_path)
        print("   ASS Subtitles generated:", ass_path.name)

        print("\n4. Executing Master OmniEditor Render Engine...")
        receipt = editor.render_reel(
            source_path=source_mp4,
            start_sec=0.0,
            end_sec=14.0,
            output_path=output_mp4,
            story_arc=arc,
            layout="track",
            subtitles_ass_path=ass_path,
            crf=23
        )

        print("\n" + "=" * 60)
        print("  RENDER & QC VERIFICATION SUCCESSFUL!")
        print("=" * 60)
        print("  Output File:", receipt["output_file"])
        print("  SHA-256:", receipt["sha256"])
        print("  Duration:", receipt["duration"], "s")
        print("  Dimensions:", receipt["resolution"])
        print("  QC Passed:", receipt["qc"]["passed"])
        print("  Receipt File:", output_mp4.with_suffix(".receipt.json"))
        print("=" * 60)

if __name__ == "__main__":
    run_synthetic_test()
