"""
Audio Mastering and Sound Design Engine.
Applies:
- EBU R128 loudness normalization (-14 LUFS, -1.5 dBTP target for Instagram & Shorts)
- Speech clarity EQ (highpass 80Hz, presence boost)
- Background music ducking under speech (-16 dB)
- Payoff climax audio swell
"""
from pathlib import Path
from typing import Optional, Dict, Any

class SoundDesigner:
    def __init__(self, target_lufs: float = -14.0, true_peak: float = -1.5):
        self.target_lufs = target_lufs
        self.true_peak = true_peak

    def build_audio_filtergraph(
        self,
        has_voice: bool = True,
        bg_music_path: Optional[Path] = None,
        payoff_sec: float = 0.0,
        music_gain: float = 0.15,
        total_duration: float = 30.0
    ) -> str:
        """
        Builds FFmpeg filtergraph for high-impact vertical short audio.
        [0:a] is primary clip audio. [1:a] is optional background music.
        """
        if not bg_music_path or not bg_music_path.is_file():
            # Speech vocal enhancement + loudness norm only
            return (
                f"[0:a]highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2.5,"
                f"loudnorm=I={self.target_lufs}:TP={self.true_peak}:LRA=11[aout]"
            )

        # Climax music delay calculation
        delay_ms = int(max(0.0, payoff_sec - 1.5) * 1000) # Start music swell 1.5s before payoff
        music_dur = max(1.0, total_duration - max(0.0, payoff_sec - 1.5))

        return (
            # Voice processing
            f"[0:a]highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2.5[voice];"
            # Background music ducking & fade
            f"[1:a]atrim=0:{music_dur:.3f},asetpts=PTS-STARTPTS,"
            f"volume={music_gain:.3f},afade=t=in:st=0:d=0.8,"
            f"adelay={delay_ms}:all=1[music];"
            # Mix with sidechain-like presence
            f"[voice][music]amix=inputs=2:duration=first:dropout_transition=0,"
            f"loudnorm=I={self.target_lufs}:TP={self.true_peak}:LRA=11[aout]"
        )
