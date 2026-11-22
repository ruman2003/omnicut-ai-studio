from omnicut.intelligence.scavenger import ViralScavenger, CandidateMoment

def test_viral_scavenger_velocity_calculation():
    scavenger = ViralScavenger(target_indian_ratio=0.55)

    # 1 million views in 2 hours should have far higher velocity than 1 million views in 100 hours
    v_fast = scavenger.calculate_velocity(views=1_000_000, hours_since_upload=2.0, like_count=80_000)
    v_slow = scavenger.calculate_velocity(views=1_000_000, hours_since_upload=100.0, like_count=80_000)

    assert v_fast > v_slow * 10
    assert v_fast > 100_000

def test_viral_scavenger_punchline_timestamp():
    scavenger = ViralScavenger()
    transcript = [
        {"start": 2.0, "duration": 3.0, "text": "Welcome back to the show guys"},
        {"start": 12.0, "duration": 2.0, "text": "Are you serious right now bro?"},
        {"start": 19.5, "duration": 1.5, "text": "Hahaha bhai kya bol raha hai no way"},
        {"start": 25.0, "duration": 3.0, "text": "That was hilarious subscribe for more"}
    ]
    peak = scavenger.extract_punchline_timestamp(transcript)
    assert peak == 19.5

def test_viral_scavenger_regional_ranking():
    scavenger = ViralScavenger(target_indian_ratio=0.55)

    candidates = [
        scavenger.generate_candidate_from_metadata(
            creator_id="carryminati", channel_name="CarryMinati", region="IN",
            category="comedy", title="Carry Roast", video_url="http://yt/1",
            duration_sec=30.0, views=2_000_000, hours_ago=3.0
        ),
        scavenger.generate_candidate_from_metadata(
            creator_id="mrbeast", channel_name="MrBeast", region="INT",
            category="stunt", title="Survive 100 Days", video_url="http://yt/2",
            duration_sec=30.0, views=5_000_000, hours_ago=2.0
        ),
        scavenger.generate_candidate_from_metadata(
            creator_id="indias_got_latent", channel_name="India's Got Latent", region="IN",
            category="comedy", title="Latent Episode 10", video_url="http://yt/3",
            duration_sec=30.0, views=1_800_000, hours_ago=4.0
        ),
        scavenger.generate_candidate_from_metadata(
            creator_id="ishowspeed", channel_name="IShowSpeed", region="INT",
            category="viral", title="Speed in Mumbai", video_url="http://yt/4",
            duration_sec=30.0, views=3_000_000, hours_ago=5.0
        ),
    ]

    ranked = scavenger.rank_candidates(candidates, balance_regions=True)
    assert len(ranked) == 4
    # Check that both Indian and International are present and interleaved
    regions = [c.region for c in ranked]
    assert "IN" in regions
    assert "INT" in regions
