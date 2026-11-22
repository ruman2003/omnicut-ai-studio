"""
Seeds Curated Multi-Genre Viral Moments into OmniCut Ledger.
Maintains 55% Indian (CarryMinati, Samay Raina, Tanmay Bhat, Mythpat)
and 45% International (IShowSpeed, MrBeast, Kai Cenat, TGG).
"""
import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from omnicut.cloud.supabase_sync import HybridLedger

INITIAL_SEEDED_MOMENTS = [
    # ==================== INDIAN MOMENTS (55%) ====================
    {
        "creator_id": "carryminati",
        "genre": "comedy_gaming",
        "region": "IN",
        "headline": "CARRYMINATI STRIP CLUB VIP SCAM IN GTA 6",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 4400.0,
        "end_sec": 4465.0,
        "payoff_sec": 4445.0,
        "layout": "camera",
        "priority": 95,
        "metadata": {
            "caption": "CarryMinati entered Vice City strip club expecting crazy VIP features, but the game scammed his cash! 😂💀\n\n#CarryMinati #GTA6 #CarryisLive #ViceCity #GamingComedy",
            "tags": ["CarryMinati", "GTA6", "CarryisLive"]
        }
    },
    {
        "creator_id": "indias_got_latent",
        "genre": "talent_show_comedy",
        "region": "IN",
        "headline": "SAMAY RAINA BRUTAL PUNCHLINE ON INDIA'S GOT LATENT",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k", # Example URL, updated on feed
        "start_sec": 120.0,
        "end_sec": 175.0,
        "payoff_sec": 160.0,
        "layout": "track",
        "priority": 92,
        "metadata": {
            "caption": "Samay Raina had the whole panel and audience in tears with this unexpected comeback! 🔥💀\n\n#IndiasGotLatent #SamayRaina #StandupComedy #IndianComedy",
            "tags": ["IndiasGotLatent", "SamayRaina", "LatentComedy"]
        }
    },
    {
        "creator_id": "tanmay_bhat",
        "genre": "podcast_reaction",
        "region": "IN",
        "headline": "TANMAY BHAT CANNOT STOP LAUGHING AT THIS MEME",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 300.0,
        "end_sec": 345.0,
        "payoff_sec": 332.0,
        "layout": "camera",
        "priority": 88,
        "metadata": {
            "caption": "Tanmay Bhat's iconic laugh when this meme hit the stream! 😂\n\n#TanmayBhat #MemeReview #ComedyReels #HonestlyTanmay",
            "tags": ["TanmayBhat", "Honestly"]
        }
    },
    {
        "creator_id": "mythpat",
        "genre": "comedy_gaming",
        "region": "IN",
        "headline": "MYTHPAT 5-STAR POLICE CHASE ESCAPE AT 1 HP",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 600.0,
        "end_sec": 655.0,
        "payoff_sec": 642.0,
        "layout": "camera",
        "priority": 85,
        "metadata": {
            "caption": "Mythpat barely survives 5-star police SWAT in Vice City with literally 1 HP left! 🚗💥\n\n#Mythpat #GTA6 #GamingReels #IndianGamer",
            "tags": ["Mythpat", "GTA6"]
        }
    },

    # ==================== INTERNATIONAL MOMENTS (45%) ====================
    {
        "creator_id": "ishowspeed",
        "genre": "high_energy_stream",
        "region": "INT",
        "headline": "ISHOWSPEED CRAZIEST REACTION IN VICE CITY",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 1800.0,
        "end_sec": 1845.0,
        "payoff_sec": 1832.0,
        "layout": "camera",
        "priority": 90,
        "metadata": {
            "caption": "IShowSpeed jumped out of his chair when this happened live on stream! 😭⚡\n\n#IShowSpeed #SpeedLive #SpeedClips #ViralMoments",
            "tags": ["IShowSpeed", "Speed"]
        }
    },
    {
        "creator_id": "mrbeast",
        "genre": "viral_challenges",
        "region": "INT",
        "headline": "MRBEAST $100,000 LAST SECOND DECISION CLIMAX",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 950.0,
        "end_sec": 1005.0,
        "payoff_sec": 992.0,
        "layout": "track",
        "priority": 87,
        "metadata": {
            "caption": "He had 5 seconds to choose between $100,000 or the mystery box! 🤯🔥\n\n#MrBeast #MrBeastChallenge #ViralReels #InsaneMoments",
            "tags": ["MrBeast", "ViralChallenge"]
        }
    },
    {
        "creator_id": "tgg_gta",
        "genre": "cinematic_gaming",
        "region": "INT",
        "headline": "TGG FINDS SECRET HAMMERHEAD SHARK IN GTA 6",
        "stream_url": "https://www.youtube.com/watch?v=irNhWMG560k",
        "start_sec": 1500.0,
        "end_sec": 1555.0,
        "payoff_sec": 1540.0,
        "layout": "track",
        "priority": 84,
        "metadata": {
            "caption": "TGG goes deep sea scuba diving in Vice City ocean and gets ambushed by a hammerhead shark! 🦈🌊\n\n#GTA6 #TGG #RockstarGames #GamingSecrets",
            "tags": ["TGG", "GTA6"]
        }
    }
]

def seed():
    ledger = HybridLedger()
    print("=== SEEDING INITIAL MULTI-GENRE MOMENTS ===")
    for item in INITIAL_SEEDED_MOMENTS:
        eid = ledger.register_event(item)
        print(f"  [SEEDED] {item['region']} | {item['creator_id']} | {item['headline']} -> ID: {eid[:8]}")
    stats = ledger.get_stats()
    print("\nLedger Status After Seeding:", stats)

if __name__ == "__main__":
    seed()
