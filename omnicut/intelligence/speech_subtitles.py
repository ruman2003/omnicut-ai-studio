"""
0.001% Animated Word-by-Word Subtitle Engine (Hormozi / MrBeast Style).
Generates high-retention ASS (Advanced SubStation Alpha) subtitles with:
- Word-level active pop & color highlight
- Devanagari / Hindi font support (Nirmala UI, Noto Sans Devanagari)
- Social UI safe area positioning (clears Instagram reels bottom UI)
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import re

def escape_ass(text: str) -> str:
    """Sanitizes text for ASS format, stripping brackets and control characters."""
    text = re.sub(r'[\{\}\\\r\n\t]', ' ', str(text))
    return ' '.join(text.split())

def format_ass_timestamp(seconds: float) -> str:
    """Formats float seconds into ASS timestamp H:MM:SS.cs"""
    cs = max(0, round(seconds * 100))
    hours = cs // 360000
    minutes = (cs // 6000) % 60
    secs = (cs // 100) % 60
    centis = cs % 100
    return f"{hours}:{minutes:02}:{secs:02}.{centis:02}"


class SubtitleEngine:
    def __init__(self, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height

    def generate_animated_ass(
        self,
        word_cues: List[Dict[str, Any]],
        output_path: Path,
        highlight_color: str = "&H0000F6FF&", # Electric Yellow in BGR ASS format
        primary_color: str = "&H00FFFFFF&",    # Crisp White
        font_name: str = "Nirmala UI",
        words_per_batch: int = 4
    ) -> Path:
        """
        Takes list of {'word': str, 'start': float, 'end': float}
        and writes word-by-word highlighted ASS script.
        """
        font_size = max(24, int(self.w * 0.055)) # Scale dynamically with resolution
        margin_v = int(self.h * 0.22)            # Safe area 22% above bottom social UI

        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {self.w}
PlayResY: {self.h}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{primary_color},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,4,2,2,{int(self.w * 0.08)},{int(self.w * 0.08)},{margin_v},1
Style: Hook,{font_name},{int(font_size * 1.15)},&H0000FFFF,&H000000FF,&H00000000,&HA0000000,-1,0,0,0,100,100,2,0,1,5,3,8,{int(self.w * 0.05)},{int(self.w * 0.05)},{int(self.h * 0.15)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        dialogue_lines: List[str] = []

        # Group words into short dynamic reading chunks (3-4 words)
        chunks: List[List[Dict[str, Any]]] = []
        for i in range(0, len(word_cues), words_per_batch):
            chunks.append(word_cues[i : i + words_per_batch])

        for chunk in chunks:
            if not chunk:
                continue

            for active_idx, active_word in enumerate(chunk):
                w_start = format_ass_timestamp(active_word["start"])
                w_end = format_ass_timestamp(active_word["end"])

                # Assemble styled sentence where active word is highlighted and scaled up
                line_parts: List[str] = []
                for idx, w in enumerate(chunk):
                    clean_w = escape_ass(w["word"]).upper()
                    if idx == active_idx:
                        # Active word: Highlight color + 115% scale pop
                        line_parts.append(r"{\c" + highlight_color + r"\fscx115\fscy115}" + clean_w + r"{\r}")
                    else:
                        line_parts.append(clean_w)

                rendered_text = " ".join(line_parts)
                dialogue_lines.append(f"Dialogue: 0,{w_start},{w_end},Default,,0,0,0,,{rendered_text}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(header + "\n".join(dialogue_lines) + "\n", encoding="utf-8")
        return output_path
