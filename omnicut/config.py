"""
OmniCut Configuration and Environment Settings.
Governs multi-genre quotas, storage directories, and provider credentials.
"""
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

@dataclass
class StudioConfig:
    # Directories
    root_dir: Path = ROOT_DIR
    data_dir: Path = field(default_factory=lambda: ROOT_DIR / "data")
    media_dir: Path = field(default_factory=lambda: ROOT_DIR / "data" / "media")
    renders_dir: Path = field(default_factory=lambda: ROOT_DIR / "data" / "renders")
    cache_dir: Path = field(default_factory=lambda: ROOT_DIR / "data" / "cache")
    temp_dir: Path = field(default_factory=lambda: ROOT_DIR / "data" / "temp")
    db_path: Path = field(default_factory=lambda: ROOT_DIR / "data" / "omnicut.db")
    
    # Editorial & Render Standards (0.001% Elite Specs)
    target_width: int = 1080
    target_height: int = 1920
    target_fps: int = 30
    crf: int = 20
    preset: str = "veryfast"
    
    # Multi-Genre Audience Balance
    target_indian_ratio: float = 0.55       # 55% Indian (CarryMinati, Samay Raina, Tanmay Bhat)
    target_international_ratio: float = 0.45 # 45% International (IShowSpeed, MrBeast, Kai Cenat)
    
    # Autonomous Cadence
    publish_interval_seconds: int = 900     # 15 minutes optimal algorithmic pacing
    worker_lease_seconds: int = 900          # 15 minutes lease fencing to prevent race conditions
    max_clip_duration_seconds: int = 65     # Short-form vertical sweet spot
    min_clip_duration_seconds: int = 12
    
    # Credentials & Environment
    supabase_url: str = field(default_factory=lambda: os.environ.get("SUPABASE_URL", ""))
    supabase_key: str = field(default_factory=lambda: os.environ.get("SUPABASE_KEY", "") or os.environ.get("SUPABASE_SERVICE_KEY", ""))
    instagram_access_token: str = field(default_factory=lambda: os.environ.get("INSTAGRAM_ACCESS_TOKEN", ""))
    instagram_account_id: str = field(default_factory=lambda: os.environ.get("INSTAGRAM_ACCOUNT_ID", "17841467596649798"))
    groq_api_keys: List[str] = field(default_factory=lambda: [k.strip() for k in os.environ.get("GROQ_API_KEYS", "").split(",") if k.strip()])
    
    def ensure_directories(self):
        """Ensure all required folders exist."""
        for path in [self.data_dir, self.media_dir, self.renders_dir, self.cache_dir, self.temp_dir]:
            path.mkdir(parents=True, exist_ok=True)

# Global default config singleton
config = StudioConfig()
