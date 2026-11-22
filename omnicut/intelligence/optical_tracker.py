"""
0.001% Optical Motion Tracker with Ego-Motion Subtraction.
Uses OpenCV Pyramidal Lucas-Kanade optical flow to track active subjects,
subtracts camera background movement, and outputs smooth horizontal panning trajectories.
"""
from typing import List, Tuple, Dict, Any
from pathlib import Path
import subprocess
import math
import json

class OpticalTracker:
    def __init__(self, sample_fps: int = 3, preview_width: int = 160, preview_height: int = 90):
        self.sample_fps = sample_fps
        self.preview_w = preview_width
        self.preview_h = preview_height

    def extract_preview_frames(self, video_path: Path, start_sec: float, duration_sec: float):
        """Extracts scaled down grayscale raw frames via FFmpeg."""
        cmd = [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-ss", str(max(0, start_sec)),
            "-t", str(duration_sec),
            "-i", str(video_path),
            "-an",
            "-vf", f"fps={self.sample_fps},scale={self.preview_w}:{self.preview_h},format=gray",
            "-f", "rawvideo", "pipe:1"
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        if result.returncode != 0:
            return None
        return result.stdout

    def compute_trajectory(self, video_path: Path, start_sec: float, duration_sec: float) -> List[Tuple[float, float]]:
        """
        Computes (time_sec, focus_x) normalized coordinates [0.0..1.0] across the clip duration.
        Subtracts camera movement so framing stays centered on the active subject.
        """
        try:
            import cv2
            import numpy as np
        except ImportError:
            # Fallback if cv2 is not present
            return [(0.0, 0.5), (duration_sec, 0.5)]

        raw_bytes = self.extract_preview_frames(video_path, start_sec, duration_sec)
        frame_size = self.preview_w * self.preview_h
        if not raw_bytes or len(raw_bytes) < frame_size:
            return [(0.0, 0.5), (duration_sec, 0.5)]

        num_frames = len(raw_bytes) // frame_size
        frames = [
            np.frombuffer(raw_bytes[i * frame_size : (i + 1) * frame_size], dtype=np.uint8).reshape(self.preview_h, self.preview_w)
            for i in range(num_frames)
        ]

        anchors: List[Tuple[float, float]] = []
        current_focus = 0.5
        smoothing_factor = 0.65 # Exponential Moving Average (EMA) weight

        for idx in range(num_frames):
            timestamp = idx / float(self.sample_fps)
            if idx == 0:
                anchors.append((round(timestamp, 3), round(current_focus, 4)))
                continue

            prev_frame = frames[idx - 1]
            curr_frame = frames[idx]

            # Detect corners with Shi-Tomasi
            points = cv2.goodFeaturesToTrack(prev_frame, maxCorners=120, qualityLevel=0.015, minDistance=3)
            if points is None or len(points) < 6:
                anchors.append((round(timestamp, 3), round(current_focus, 4)))
                continue

            # Calculate sparse Optical Flow using Lucas-Kanade
            next_points, status, _ = cv2.calcOpticalFlowPyrLK(
                prev_frame, curr_frame, points, None, winSize=(13, 13), maxLevel=2
            )
            if next_points is None:
                anchors.append((round(timestamp, 3), round(current_focus, 4)))
                continue

            valid = status.ravel().astype(bool)
            p0 = points[valid].reshape(-1, 2)
            p1 = next_points[valid].reshape(-1, 2)

            if len(p1) < 5:
                anchors.append((round(timestamp, 3), round(current_focus, 4)))
                continue

            # Compute displacement vectors
            delta = p1 - p0
            # Background camera ego-motion estimation via median displacement
            bg_motion = np.median(delta, axis=0)
            residual = np.linalg.norm(delta - bg_motion, axis=1)

            # Isolate independent subject motion
            residual_threshold = max(1.2, 2.0 * float(np.median(residual)))
            foreground_mask = residual > residual_threshold

            if np.count_nonzero(foreground_mask) >= 3:
                target_x = float(np.median(p1[foreground_mask, 0]) / self.preview_w)
            else:
                # If no strong foreground motion, center on weighted activity
                target_x = float(np.mean(p1[:, 0]) / self.preview_w)

            target_x = max(0.15, min(0.85, target_x))
            # Smooth transition to prevent jarring camera cuts
            current_focus = smoothing_factor * current_focus + (1.0 - smoothing_factor) * target_x
            anchors.append((round(timestamp, 3), round(current_focus, 4)))

        return anchors

    def build_ffmpeg_crop_filter(self, anchors: List[Tuple[float, float]], out_w: int, out_h: int) -> str:
        """
        Builds a continuous dynamic crop filter expression for FFmpeg.
        Interpolates smoothly between anchors over time t.
        """
        if not anchors:
            return f"crop=w='min(iw,ih*9/16)':h=ih:x='(iw-ow)/2':y=0,scale={out_w}:{out_h}"

        # Subsample anchors to keep filter expression concise (max 20 keyframes)
        step = max(1, len(anchors) // 18)
        sampled = anchors[::step]
        if sampled[-1] != anchors[-1]:
            sampled.append(anchors[-1])

        first_t, first_x = sampled[0]
        expr = f"{first_x:.4f}"
        for (t0, x0), (t1, x1) in zip(sampled, sampled[1:]):
            dur = max(0.01, t1 - t0)
            diff = x1 - x0
            if abs(diff) > 0.005:
                expr += f"+({diff:.4f})*clip((t-{t0:.3f})/{dur:.3f},0,1)"

        return (
            f"crop=w='min(iw,ih*9/16)':h=ih:x='clip(iw*({expr})-ow/2,0,iw-ow)':y=0,"
            f"scale={out_w}:{out_h}:force_original_aspect_ratio=decrease,pad={out_w}:{out_h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        )
