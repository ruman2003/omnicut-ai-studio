from omnicut.intelligence.model_router import FrontierModelRouter

def test_model_router_fallback():
    router = FrontierModelRouter()
    # When no external cloud keys are set, heuristic fallback fires reliably
    resp = router.call_chat_completion([
        {"role": "user", "content": "Samay Raina roast on India's Got Latent"}
    ])

    assert resp.success is True
    assert "SAMAY RAINA" in resp.text
    assert resp.model_name == "omnicut-heuristic-v2"

def test_model_router_viral_hook():
    router = FrontierModelRouter()
    hook = router.generate_viral_hook(
        transcript="Bhai ye banda itna funny hai ki judge has has ke pagal ho gaye",
        creator_name="India's Got Latent"
    )

    assert len(hook) > 5
    assert isinstance(hook, str)
