from omnicut.intelligence.optical_tracker import OpticalTracker

def test_optical_tracker_crop_filter():
    tracker = OpticalTracker()
    anchors = [(0.0, 0.5), (1.5, 0.6), (3.0, 0.45), (4.5, 0.5)]
    crop_filter = tracker.build_ffmpeg_crop_filter(anchors, out_w=1080, out_h=1920)
    
    assert "crop=" in crop_filter
    assert "scale=1080:1920" in crop_filter
    assert "pad=1080:1920" in crop_filter
    assert "setsar=1" in crop_filter

def test_empty_anchors_fallback():
    tracker = OpticalTracker()
    crop_filter = tracker.build_ffmpeg_crop_filter([], out_w=1080, out_h=1920)
    assert "scale=1080:1920" in crop_filter
