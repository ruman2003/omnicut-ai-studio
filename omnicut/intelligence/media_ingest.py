"""
OmniCut Genuine Media Ingest Department.
Downloads genuine video footage and livestream excerpts using:
1. yt-dlp with YouTube Cookies bypass
2. FFmpeg high-speed direct stream slicing
3. Fallback to local operator media archives
Never falls back to synthetic video patterns when live publishing is active.
"""
from pathlib import Path
from typing import Optional, Dict, Any, List
import subprocess
import shutil
import uuid
import re
import os
import json

from omnicut.config import config

class MediaIngestWorker:
    def __init__(self, cookies_path: Optional[Path] = None):
        self.ytdlp_bin = shutil.which("yt-dlp") or "yt-dlp"
        self.ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
        self.cookies_path = cookies_path or (config.data_dir / "youtube_cookies.txt")

    def download_slice(
        self,
        video_url: str,
        start_sec: float,
        duration_sec: float,
        output_path: Path
    ) -> Path:
        """
        Downloads the exact [start_sec .. start_sec + duration_sec] segment
        from a YouTube video or stream into a clean MP4 file.
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 1. If it's already a local file, pass it directly
        local_p = Path(video_url)
        if local_p.is_file():
            return local_p

        # Format start and end for yt-dlp
        start_h = int(start_sec // 3600)
        start_m = int((start_sec % 3600) // 60)
        start_s = int(start_sec % 60)
        start_str = f"{start_h:02}:{start_m:02}:{start_s:02}"

        end_sec = start_sec + duration_sec
        end_h = int(end_sec // 3600)
        end_m = int((end_sec % 3600) // 60)
        end_s = int(end_sec % 60)
        end_str = f"{end_h:02}:{end_m:02}:{end_s:02}"

        section_spec = f"*{start_str}-{end_str}"

        cmd = [
            self.ytdlp_bin,
            "--no-playlist",
            "--download-sections", section_spec,
            "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "--merge-output-format", "mp4",
            "-o", str(output_path),
            "--force-overwrites"
        ]

        if self.cookies_path.is_file():
            cmd += ["--cookies", str(self.cookies_path)]

        cmd.append(video_url)

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if res.returncode == 0 and output_path.exists() and output_path.stat().st_size > 100_000:
            return output_path

        # Direct stream URL extraction via yt-dlp + FFmpeg direct slice fallback
        try:
            url_cmd = [self.ytdlp_bin, "-g", "-f", "best[ext=mp4]/best", video_url]
            if self.cookies_path.is_file():
                url_cmd += ["--cookies", str(self.cookies_path)]
            u_res = subprocess.run(url_cmd, capture_output=True, text=True, timeout=30)
            if u_res.returncode == 0 and u_res.stdout.strip():
                direct_stream_url = u_res.stdout.strip().splitlines()[0]
                ff_cmd = [
                    self.ffmpeg_bin, "-nostdin", "-hide_banner", "-y", "-v", "error",
                    "-ss", str(start_sec),
                    "-t", str(duration_sec),
                    "-i", direct_stream_url,
                    "-c:v", "libx264", "-c:a", "aac",
                    str(output_path)
                ]
                ff_res = subprocess.run(ff_cmd, capture_output=True, timeout=60)
                if ff_res.returncode == 0 and output_path.exists() and output_path.stat().st_size > 100_000:
                    return output_path
        except Exception:
            pass

        raise RuntimeError(f"Ingest failed for {video_url}: {res.stderr[:300]}")
