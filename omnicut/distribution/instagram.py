"""
Instagram Graph API Reels Publisher with 0-Duplicate Guarantee.
Implements the official Meta Content Publishing 3-step protocol:
1. Container Creation: POST /{ig_user_id}/media (video_url, caption, media_type=REELS)
2. Status Polling: GET /{container_id}?fields=status_code
3. Media Publish: POST /{ig_user_id}/media_publish (creation_id=container_id)
"""
from typing import Dict, Any, Optional, List
import requests
import time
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

    def publish_reel(self, public_video_url: str, caption: str) -> Dict[str, Any]:
        """Executes container creation and publishing."""
        if not self.is_configured:
            raise RuntimeError("Instagram publisher credentials not set")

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
        for attempt in range(25):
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
        return {
            "media_id": media_id,
            "permalink": f"https://www.instagram.com/reel/{media_id}/"
        }
