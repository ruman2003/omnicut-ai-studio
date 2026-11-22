from omnicut.editor.qc import QualityController
from pathlib import Path

def test_qc_initialization():
    qc = QualityController(target_w=1080, target_h=1920)
    assert qc.target_w == 1080
    assert qc.target_h == 1920
