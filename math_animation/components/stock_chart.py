"""Price bars with an honest zero baseline for Chapter 01."""

from manim import DOWN, UP, Line, Rectangle, VGroup

from components.theme import MUTED, PRICE, RISE, label

BASE_Y = -1.25
BAR_SCALE = 0.00019  # 10,000 won -> 1.9 scene units


def price_bar(price: int, x: float, *, caption: str, color: str = PRICE) -> VGroup:
    height = price * BAR_SCALE
    bar = Rectangle(width=1.55, height=height, fill_color=color, fill_opacity=0.9, stroke_width=0)
    bar.move_to([x, BASE_Y + height / 2, 0])
    value = label(f"{price:,}원", size=35, color=color).next_to(bar, UP, buff=0.2)
    name = label(caption, size=27, color=MUTED).next_to(bar, DOWN, buff=0.2)
    return VGroup(bar, value, name)


def tenth_guides(bar: Rectangle) -> VGroup:
    """Divide the current bar visually into ten equal 10% pieces."""
    left = bar.get_left()[0]
    right = bar.get_right()[0]
    bottom = bar.get_bottom()[1]
    return VGroup(*(
        Line([left, bottom + bar.height * i / 10, 0], [right, bottom + bar.height * i / 10, 0],
             color=MUTED, stroke_width=1.2)
        for i in range(1, 10)
    ))


def tenth_piece(bar: Rectangle) -> Rectangle:
    """A colored copyable tenth of the *current* price, not of the old base price."""
    height = bar.height / 10
    piece = Rectangle(width=bar.width, height=height, fill_color=RISE, fill_opacity=1, stroke_width=0)
    piece.move_to([bar.get_center()[0], bar.get_top()[1] - height / 2, 0])
    return piece


def segmented_price_bar(base_price: int, gain: int, x: float, *, caption: str) -> VGroup:
    """One existing price body plus a visible gain, shared by the chapter handoff."""
    body = price_bar(base_price, x, caption="")[0]
    full = price_bar(base_price + gain, x, caption=caption)
    piece = Rectangle(width=body.width, height=gain * BAR_SCALE,
                      fill_color=RISE, fill_opacity=1, stroke_width=0)
    piece.move_to([x, body.get_top()[1] + piece.height / 2, 0])
    return VGroup(body, piece, full[1], full[2])
