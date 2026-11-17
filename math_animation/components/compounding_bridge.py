"""Identical handoff frame shared by Chapters 02 and 03."""

from manim import Rectangle, VGroup

from components.theme import GOLD, MUTED, PRICE, label

BASE_Y = -1.35
HEIGHT_PER_WON = 0.00010


def bridge_bar(price, x, caption):
    height = price * HEIGHT_PER_WON
    body = Rectangle(width=1.65, height=height, fill_color=PRICE,
                     fill_opacity=0.92, stroke_width=0)
    body.move_to([x, BASE_Y + height / 2, 0])
    amount = label(f"{price:,}원", size=34, color=PRICE)
    amount.move_to([x, BASE_Y + height + 0.34, 0])
    name = label(caption, size=30, color=MUTED).move_to([x, -1.75, 0])
    return VGroup(body, amount, name)


def bridge_view():
    title = label("같은 연 100%, 붙이는 횟수를 바꾸면?", size=40)
    title.move_to([0, 3.20, 0])
    note = label("같은 10,000원에서 출발", size=30, color=MUTED)
    note.move_to([0, 2.46, 0])
    left = bridge_bar(20_000, -3.1, "한 번에 +100%")
    right = bridge_bar(22_500, 3.1, "두 번에 +50%씩")
    left_math = label("10,000 × 2", size=31).move_to([-3.1, -2.38, 0])
    right_math = label("10,000 × 1.5 × 1.5", size=31).move_to([3.1, -2.38, 0])
    question = label("더 자주 나누어 붙이면?", size=37, color=GOLD)
    question.move_to([0, -3.22, 0])
    return VGroup(title, note, left, right, left_math, right_math, question)
