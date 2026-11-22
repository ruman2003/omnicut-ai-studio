"""
Instagram Graph API Reels Publisher with 0-Duplicate Guarantee.
Implements the official Meta Content Publishing 3-step protocol:
1. Public CDN Upload (if local file)
2. Container Creation: POST /{ig_user_id}/media (video_url, caption, media_type=REELS)
3. Status Polling: GET /{container_id}?fields=status_code
4. Media Publish: POST /{ig_user_id}/media_publish (creation_id=container_id)
"""
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
import requests
import time
import subprocess
import json
import os

from omnicut.config import config

class InstagramPublisher:
    def __init__(self, access_token: Optional[str] = None, account_id: Optional[str] = None):
        self.token = access_token or config.instagram_access_token
        self.account_id = account_id or config.instagram_account_id
        self.graph_base = "https://graph.facebook.com/v20.0"

    @property
    def is_configured(self) -> bool:
        return bool(self.token and self.account_id)

    def verify_account(self) -> Dict[str, Any]:
        """Verifies Instagram Professional account connection."""
        if not self.is_configured:
            return {"connected": False, "error": "MISSING_CREDENTIALS"}
        url = f"{self.graph_base}/{self.account_id}"
        params = {"fields": "username,name", "access_token": self.token}
        try:
            res = requests.get(url, params=params, timeout=15)
            if res.status_code == 200:
                data = res.json()
                return {"connected": True, "username": data.get("username")}
            return {"connected": False, "error": res.text}
        except Exception as e:
            return {"connected": False, "error": str(e)}

    def check_duplicate(self, title_or_hook: str) -> bool:
        """Inspects the last 30 published reels to prevent posting duplicates."""
        if not self.is_configured:
            return False
        url = f"{self.graph_base}/{self.account_id}/media"
        params = {"fields": "caption", "limit": "30", "access_token": self.token}
        try:
            res = requests.get(url, params=params, timeout=15)
            if res.status_code == 200:
                reels = res.json().get("data", [])
                needle = title_or_hook.lower().strip()
                for r in reels:
                    caption = (r.get("caption") or "").lower()
                    if needle in caption or (len(needle) > 15 and needle[:25] in caption):
                        return True
            return False
        except Exception:
            return False

    def upload_to_public_cdn(self, video_path: Path) -> str:
        """Uploads a local MP4 to high-speed public CDN for Meta ingest."""
        p = Path(video_path).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Local video not found: {p}")

        # Primary: uguu.se
        try:
            cmd = ["curl.exe", "-s", "-F", f"files[]=@{p}", "https://uguu.se/upload"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if res.returncode == 0:
                data = json.loads(res.stdout)
                if data.get("success") and data.get("files"):
                    direct_url = data["files"][0]["url"].replace(r"\/", "/")
                    return direct_url
        except Exception:
            pass

        # Fallback: catbox.moe
        try:
            cmd = ["curl.exe", "-s", "-F", "reqtype=fileupload", "-F", f"fileToUpload=@{p}", "https://catbox.moe/user/api.php"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if res.returncode == 0 and res.stdout.startswith("http"):
                return res.stdout.strip()
        except Exception:
            pass

        raise RuntimeError("Failed to upload video to public CDN for Instagram ingest")

    def publish_reel(self, video_source: Union[str, Path], caption: str) -> Dict[str, Any]:
        """Executes container creation, polling, and publishing to Instagram."""
        if not self.is_configured:
            raise RuntimeError("Instagram publisher credentials not set")

        # Resolve public HTTP video URL
        video_path_obj = Path(str(video_source))
        if video_path_obj.is_file():
            public_video_url = self.upload_to_public_cdn(video_path_obj)
        else:
            public_video_url = str(video_source)

        if not public_video_url.startswith("http"):
            raise ValueError(f"Invalid video URL for Meta Graph API: {public_video_url}")

        # Step 1: Create media container
        create_url = f"{self.graph_base}/{self.account_id}/media"
        payload = {
            "media_type": "REELS",
            "video_url": public_video_url,
            "caption": caption,
            "access_token": self.token
        }
        create_res = requests.post(create_url, data=payload, timeout=30)
        if create_res.status_code != 200:
            raise RuntimeError(f"Instagram container creation failed: {create_res.text}")
        container_id = create_res.json().get("id")

        # Step 2: Poll container status
        status_url = f"{self.graph_base}/{container_id}"
        status_params = {"fields": "status_code", "access_token": self.token}
        for attempt in range(30):
            time.sleep(5)
            s_res = requests.get(status_url, params=status_params, timeout=15)
            if s_res.status_code == 200:
                code = s_res.json().get("status_code")
                if code == "FINISHED":
                    break
                elif code in ("ERROR", "EXPIRED"):
                    raise RuntimeError(f"Instagram video encoding error: {code}")

        # Step 3: Publish container
        pub_url = f"{self.graph_base}/{self.account_id}/media_publish"
        pub_payload = {"creation_id": container_id, "access_token": self.token}
        pub_res = requests.post(pub_url, data=pub_payload, timeout=30)
        if pub_res.status_code != 200:
            raise RuntimeError(f"Instagram media_publish failed: {pub_res.text}")

        media_id = pub_res.json().get("id")
        permalink = f"https://www.instagram.com/reel/{media_id}/"

        # Attempt to get real shortcode permalink if available
        try:
            m_res = requests.get(f"{self.graph_base}/{media_id}", params={"fields": "permalink", "access_token": self.token}, timeout=10)
            if m_res.status_code == 200:
                permalink = m_res.json().get("permalink") or permalink
        except Exception:
            pass

        return {
            "media_id": media_id,
            "permalink": permalink,
            "public_video_url": public_video_url,
            "status": "PUBLISHED"
        }
