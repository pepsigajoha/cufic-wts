"""Short, readable formula text; Chapter 01 needs no LaTeX installation."""

from manim import Text

from components.theme import FONT, TEXT


def formula(content: str, *, size: int = 47, color: str = TEXT) -> Text:
    return Text(content, font=FONT, font_size=size, color=color)
