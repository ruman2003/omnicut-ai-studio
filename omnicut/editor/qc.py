"""
0.001% Machine Post-Render Quality Control (QC).
Inspects rendered video for:
- Resolution & aspect ratio integrity
- Black frames (blackdetect)
- Frozen segments (freezedetect)
- Digital audio clipping (max clipping ratio < 0.001)
- Audio/Video stream decodability
"""
from typing import Dict, Any, List
from pathlib import Path
import subprocess
import json
import array
import re

class QualityController:
    def __init__(self, target_w: int = 1080, target_h: int = 1920):
        self.target_w = target_w
        self.target_h = target_h

    def probe(self, path: Path) -> Dict[str, Any]:
        """Probes video metadata via ffprobe."""
        cmd = [
            "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            raise RuntimeError(f"FFprobe failed on {path.name}")
        data = json.loads(res.stdout)
        video_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
        audio_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
        if not video_streams:
            raise ValueError("No video stream found in asset")
        v = video_streams[0]
        duration = float(data.get("format", {}).get("duration") or v.get("duration") or 0.0)
        return {
            "width": int(v.get("width", 0)),
            "height": int(v.get("height", 0)),
            "duration": duration,
            "has_audio": len(audio_streams) > 0,
            "codec": v.get("codec_name")
        }

    def inspect(self, video_path: Path, expected_duration: float) -> Dict[str, Any]:
        """Runs comprehensive technical QC checks."""
        issues: List[str] = []
        meta = self.probe(video_path)

        if abs(meta["duration"] - expected_duration) > 1.2:
            issues.append("DURATION_DRIFT_EXCEEDED")

        if (meta["width"], meta["height"]) != (self.target_w, self.target_h):
            issues.append(f"DIMENSIONS_MISMATCH_EXPECTED_{self.target_w}x{self.target_h}")

        if not meta["has_audio"]:
            issues.append("MISSING_AUDIO_STREAM")

        # Visual glitch & freeze check (sample first 60s)
        scan_sec = min(60.0, meta["duration"])
        scan_cmd = [
            "ffmpeg", "-hide_banner", "-nostdin", "-v", "info",
            "-i", str(video_path),
            "-t", str(scan_sec),
            "-vf", "scale=160:-2,blackdetect=d=0.8:pix_th=0.08,freezedetect=n=-60dB:d=2.0",
            "-an", "-f", "null", "-"
        ]
        scan_res = subprocess.run(scan_cmd, capture_output=True, text=True, timeout=60)
        if scan_res.returncode != 0:
            issues.append("VISUAL_SCAN_ERROR")
        else:
            if re.search(r"black_duration:([0-9.]+)", scan_res.stderr):
                issues.append("EXTENDED_BLACK_FRAME_DETECTED")
            if re.search(r"freeze_duration: ([0-9.]+)", scan_res.stderr):
                issues.append("EXTENDED_FREEZE_FRAME_DETECTED")

        # Audio digital clipping check
        clipping_ratio = 0.0
        if meta["has_audio"]:
            audio_cmd = [
                "ffmpeg", "-hide_banner", "-nostdin", "-v", "error",
                "-i", str(video_path),
                "-t", str(scan_sec),
                "-vn", "-ac", "1", "-ar", "16000",
                "-f", "s16le", "pipe:1"
            ]
            audio_res = subprocess.run(audio_cmd, capture_output=True, timeout=60)
            if audio_res.returncode == 0 and audio_res.stdout:
                samples = array.array("h")
                samples.frombytes(audio_res.stdout[: len(audio_res.stdout) // 2 * 2])
                if samples:
                    clipped = sum(1 for s in samples if abs(s) >= 32700)
                    clipping_ratio = clipped / len(samples)
                    if clipping_ratio >= 0.001:
                        issues.append("AUDIO_DIGITAL_CLIPPING_DETECTED")

        passed = len(issues) == 0
        return {
            "passed": passed,
            "issues": issues,
            "duration": meta["duration"],
            "dimensions": [meta["width"], meta["height"]],
            "clipping_ratio": round(clipping_ratio, 6)
        }
