"""
Publishes the genuine, audited India's Got Latent Reel to Instagram.
"""
import sys
from pathlib import Path

# Add root
sys.path.insert(0, str(Path(__file__).parent.parent))

from omnicut.distribution.instagram import InstagramPublisher

def main():
    pub = InstagramPublisher()
    
    caption = (
        "POETRY ON INDIA'S GOT LATENT! 💀🔥\n\n"
        "Bro literally recited romantic Hindi poetry in front of Samay Raina and Raftaar on India's Got Latent! 😂 Watch till the end!\n\n"
        "\"Tu Prem ki Devi hai, tera Prem hi Sahara...\" 😭🙏\n\n"
        "#IndiasGotLatent #SamayRaina #Raftaar #LatentComedy #IndianStandup #ComedyReels #ReelsViral #Shorts #StandupComedy"
    )

    reel_path = Path("data/renders/latent_genuine_reel.mp4")
    print("=" * 60)
    print("Publishing genuine India's Got Latent Reel to @hritiksingh_8...")
    print(f"File: {reel_path.name} ({reel_path.stat().st_size / 1024 / 1024:.2f} MB)")
    print("=" * 60)

    res = pub.publish_reel(reel_path, caption=caption)
    print("\n[PUBLISH SUCCESS]")
    print(f"Media ID:  {res.get('media_id')}")
    print(f"Permalink: {res.get('permalink')}")
    print(f"CDN URL:   {res.get('public_video_url')}")

if __name__ == "__main__":
    main()
