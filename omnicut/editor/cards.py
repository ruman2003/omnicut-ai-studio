"""
Dynamic High-Impact Story Cards with Devanagari & Latin Typography.
Creates transparent PNG overlays for Setup, Tension, and Payoff story phases.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re

def get_font(size: int, is_hindi: bool = False):
    """Loads system Devanagari or fallback font."""
    font_candidates = []
    if is_hindi:
        font_candidates += [
            "C:/Windows/Fonts/NirmalaB.ttf",
            "C:/Windows/Fonts/Nirmala.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        ]
    font_candidates += [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/seguisb.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for candidate in font_candidates:
        if Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                continue
    return ImageFont.load_default()

def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int, max_lines: int = 3):
    """Wraps text within maximum pixel width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if current and (bbox[2] - bbox[0]) > max_width:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    return lines[:max_lines]


class StoryCardGenerator:
    def __init__(self, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height

    def create_card(
        self,
        title: str,
        subtitle: str,
        beat_type: str,
        output_path: Path
    ) -> Path:
        """Renders stylized transparent PNG card."""
        is_hindi = any('\u0900' <= c <= '\u097f' for c in (title + subtitle))
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Beat-driven color scheme
        accent_colors = {
            "setup": (0, 240, 255, 255),    # Electric Cyan
            "tension": (255, 170, 0, 255),   # Amber Warning
            "payoff": (0, 255, 136, 255),   # Neon Mint Green
            "aftermath": (220, 225, 240, 255)
        }
        accent = accent_colors.get(beat_type.lower(), (0, 240, 255, 255))

        margin_x = int(self.w * 0.08)
        card_w = self.w - (2 * margin_x)
        top_y = int(self.h * 0.12) # Upper third safe zone

        title_font = get_font(size=max(28, int(self.w * 0.052)), is_hindi=is_hindi)
        sub_font = get_font(size=max(20, int(self.w * 0.034)), is_hindi=is_hindi)

        title_lines = wrap_text(draw, title.upper(), title_font, max_width=card_w - int(self.w * 0.08))
        sub_lines = wrap_text(draw, subtitle.upper(), sub_font, max_width=card_w - int(self.w * 0.08))

        line_h_title = int(self.w * 0.065)
        line_h_sub = int(self.w * 0.045)
        card_h = (len(title_lines) * line_h_title) + (len(sub_lines) * line_h_sub) + int(self.w * 0.08)

        # Translucent pill background
        draw.rounded_rectangle(
            (margin_x, top_y, margin_x + card_w, top_y + card_h),
            radius=int(self.w * 0.025),
            fill=(10, 15, 25, 225)
        )
        # Left accent vertical indicator
        draw.rounded_rectangle(
            (margin_x, top_y, margin_x + int(self.w * 0.015), top_y + card_h),
            radius=2,
            fill=accent
        )

        curr_y = top_y + int(self.w * 0.04)
        for line in title_lines:
            draw.text((margin_x + int(self.w * 0.04), curr_y), line, font=title_font, fill=(255, 255, 255, 255))
            curr_y += line_h_title

        curr_y += 4
        for line in sub_lines:
            draw.text((margin_x + int(self.w * 0.04), curr_y), line, font=sub_font, fill=accent)
            curr_y += line_h_sub

        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path, "PNG")
        return output_path
