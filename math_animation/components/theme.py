"""Small, consistent visual vocabulary shared by every chapter."""

from manim import Text

BACKGROUND = "#101722"
PRICE = "#61D4C5"
RISE = "#F17B87"
TIME = "#C3CBD5"
TEXT = "#EFF3F8"
MUTED = "#A7B3C2"
GOLD = "#F5B35C"
FONT = "Malgun Gothic"


def label(content: str, size: int = 36, color: str = TEXT) -> Text:
    return Text(content, font=FONT, font_size=size, color=color)
