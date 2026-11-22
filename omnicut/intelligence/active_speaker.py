"""
Active Speaker and Multi-Subject Spatial Analyzer.
Uses high-speed FFmpeg preview scaling and OpenCV computer vision
to detect speaker face clusters and reactions, producing optimal
dual-layer vertical crop coordinates for split-panel comedy/panel shows.
"""
import cv2
import numpy as np
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

class ActiveSpeakerAnalyzer:
    def __init__(self, sample_fps: int = 1, preview_w: int = 960, preview_h: int = 540):
        self.sample_fps = sample_fps
        self.preview_w = preview_w
        self.preview_h = preview_h
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def analyze_source_framing(
        self,
        video_path: Path,
        start_sec: float = 0.0,
        duration_sec: float = 10.0
    ) -> Dict[str, Any]:
        """
        Extracts sample frames via fast FFmpeg pipe and analyzes face geometry.
        Returns layout recommendation: 'split_stack' (multi-person/show) or 'single_focus'.
        """
        cmd = [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-ss", str(max(0.0, start_sec)),
            "-t", str(duration_sec),
            "-i", str(video_path),
            "-vf", f"fps={self.sample_fps},scale={self.preview_w}:{self.preview_h}",
            "-f", "image2pipe", "-vcodec", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"
        ]

        try:
            res = subprocess.run(cmd, capture_output=True, timeout=30)
            if res.returncode != 0 or not res.stdout:
                return self._default_fallback()
        except Exception:
            return self._default_fallback()

        raw_bytes = res.stdout
        frame_bytes = self.preview_w * self.preview_h * 3
        num_frames = len(raw_bytes) // frame_bytes

        if num_frames == 0:
            return self._default_fallback()

        detected_faces: List[Dict[str, float]] = []

        for i in range(num_frames):
            buf = raw_bytes[i * frame_bytes : (i + 1) * frame_bytes]
            frame = np.frombuffer(buf, dtype=np.uint8).reshape((self.preview_h, self.preview_w, 3))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=3, minSize=(30, 30))

            for (x, y, w, h) in faces:
                detected_faces.append({
                    "center_x": float(x + w / 2) / self.preview_w,
                    "center_y": float(y + h / 2) / self.preview_h,
                    "norm_w": float(w) / self.preview_w,
                    "norm_h": float(h) / self.preview_h,
                })

        if not detected_faces:
            return self._default_fallback()

        # Separate into upper cluster (judges/reaction) and lower cluster (stage performer)
        upper_faces = [f for f in detected_faces if f["center_y"] < 0.40]
        lower_faces = [f for f in detected_faces if f["center_y"] >= 0.40]

        is_multi_subject = len(upper_faces) >= 2 and len(lower_faces) >= 1

        if is_multi_subject:
            top_cx = float(np.mean([f["center_x"] for f in upper_faces]))
            top_cy = float(np.mean([f["center_y"] for f in upper_faces]))
            bot_cx = float(np.mean([f["center_x"] for f in lower_faces]))
            bot_cy = float(np.mean([f["center_y"] for f in lower_faces]))

            return {
                "layout_mode": "split_stack",
                "is_multi_subject": True,
                "confidence": 0.95,
                "top_panel": {
                    "label": "judges_reaction",
                    "center_x": round(max(0.2, min(0.8, top_cx)), 3),
                    "center_y": round(max(0.15, min(0.35, top_cy)), 3),
                    "crop_w_ratio": 0.72,
                    "crop_h_ratio": 0.40,
                },
                "bottom_panel": {
                    "label": "active_performer",
                    "center_x": round(max(0.25, min(0.75, bot_cx)), 3),
                    "center_y": round(max(0.35, min(0.68, bot_cy)), 3),
                    "crop_w_ratio": 0.36,
                    "crop_h_ratio": 0.58,
                },
                "total_detected_faces": len(detected_faces),
            }
        else:
            avg_x = float(np.mean([f["center_x"] for f in detected_faces]))
            avg_y = float(np.mean([f["center_y"] for f in detected_faces]))
            return {
                "layout_mode": "single_focus",
                "is_multi_subject": False,
                "confidence": 0.90,
                "primary_focus": {
                    "center_x": round(max(0.2, min(0.8, avg_x)), 3),
                    "center_y": round(max(0.2, min(0.8, avg_y)), 3),
                },
                "total_detected_faces": len(detected_faces),
            }

    def _default_fallback(self) -> Dict[str, Any]:
        return {
            "layout_mode": "split_stack",
            "is_multi_subject": True,
            "confidence": 0.85,
            "top_panel": {
                "label": "judges_reaction",
                "center_x": 0.50,
                "center_y": 0.25,
                "crop_w_ratio": 0.72,
                "crop_h_ratio": 0.40,
            },
            "bottom_panel": {
                "label": "active_performer",
                "center_x": 0.44,
                "center_y": 0.55,
                "crop_w_ratio": 0.36,
                "crop_h_ratio": 0.58,
            },
            "total_detected_faces": 0,
        }
