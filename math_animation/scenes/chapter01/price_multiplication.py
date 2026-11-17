"""Chapter 01: one price bar becomes the next calculation's base."""

from manim import (
    DOWN, LEFT, RIGHT, UP, Circumscribe, Create, FadeIn, FadeOut,
    Indicate, Line, Rectangle, Scene, Transform, TransformFromCopy, VGroup,
)

from components.formulas import formula
from components.stock_chart import (
    BASE_Y, price_bar, segmented_price_bar, tenth_guides, tenth_piece,
)
from components.theme import BACKGROUND, GOLD, MUTED, PRICE, RISE, label

START_PRICE = 10_000
RATE = 0.10
FIRST_PRICE = round(START_PRICE * (1 + RATE))
SECOND_PRICE = round(FIRST_PRICE * (1 + RATE))
SOURCE_X = -2.5
RESULT_X = 2.5
EQUATION_Y = -2.75
NOTE_Y = 2.15


def caption(text):
    return label(text, size=32, color=RISE).move_to([0, NOTE_Y, 0])


def equation(text, size=43):
    return formula(text, size=size).move_to([0, EQUATION_Y, 0])


def change_equation(scene, existing, text, *, size=43, run_time=0.9):
    scene.play(Transform(existing, equation(text, size)), run_time=run_time)


def change_caption(scene, existing, text, *, run_time=0.8):
    scene.play(Transform(existing, caption(text)), run_time=run_time)


def opening(scene):
    title = label("주가는 왜 곱하기로 변할까?", size=45).to_edge(UP, buff=0.38)
    number = label("10,000원", size=76, color=PRICE).move_to([0, 0.7, 0])
    scene.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.8)
    scene.play(FadeIn(number, shift=UP * 0.2), run_time=1.0)
    scene.wait(0.8)
    bar = price_bar(START_PRICE, 0, caption="처음 가격")
    baseline = Line([-1.4, BASE_Y, 0], [1.4, BASE_Y, 0], color=MUTED)
    scene.play(Transform(number, bar[1]), Create(baseline),
               Create(bar[0]), FadeIn(bar[2]), run_time=1.4)
    bar.remove(bar[1])
    bar.add(number)
    scene.wait(1.8)
    return {"title": title, "bar": bar, "baseline": baseline}


def add_tenth(scene, source_body, target_price, target_caption):
    guides = tenth_guides(source_body)
    piece = tenth_piece(source_body)
    scene.play(FadeIn(guides), run_time=0.55)
    scene.play(FadeIn(piece), run_time=0.6)
    scene.wait(0.35)
    target = price_bar(target_price, RESULT_X, caption=target_caption)
    base_height = source_body.height
    base = target[0].copy().stretch_to_fit_height(base_height)
    base.move_to([RESULT_X, BASE_Y + base_height / 2, 0])
    scene.play(TransformFromCopy(source_body, base), run_time=1.3)
    added = piece.copy().move_to([RESULT_X, base.get_top()[1] + piece.height / 2, 0])
    scene.play(TransformFromCopy(piece, added), run_time=1.2)
    scene.play(FadeIn(target[1:]), run_time=0.65)
    return {"result": VGroup(base, added, target[1], target[2]),
            "guides": guides, "piece": piece}


def first_rise(scene, state):
    title, source = state["title"], state["bar"]
    new_title = label("10%는 지금 가격의 열 칸 중 한 칸", size=39).to_edge(UP, buff=0.38)
    scene.play(Transform(title, new_title), source.animate.shift(LEFT * 2.5),
               FadeOut(state["baseline"]), run_time=1.05)
    note = caption("10,000원의 한 칸은 1,000원")
    scene.play(FadeIn(note), run_time=0.65)
    visual = add_tenth(scene, source[0], FIRST_PRICE, "한 칸을 더한 가격")
    calc = equation("10,000 + 1,000 = 11,000")
    scene.play(FadeIn(calc), run_time=0.75)
    scene.wait(0.8)
    change_equation(scene, calc, "10,000 × 1.1 = 11,000")
    scene.wait(1.6)
    return {"title": title, "source": source, "current": visual["result"],
            "guides": visual["guides"], "piece": visual["piece"],
            "note": note, "calc": calc}


def second_rise(scene, state):
    title = state["title"]
    new_title = label("이번 기준은 이미 11,000원", size=43).to_edge(UP, buff=0.38)
    current = state["current"]
    scene.play(Transform(title, new_title), FadeOut(state["source"]),
               FadeOut(state["guides"]), FadeOut(state["piece"]),
               current.animate.shift(LEFT * 5), run_time=1.25)
    scene.play(current[1].animate.set_fill(PRICE), run_time=0.65)
    change_equation(scene, state["calc"], "11,000 + ? = ?", run_time=0.75)
    change_caption(scene, state["note"], "11,000원의 한 칸은 1,100원")
    source_body = VGroup(current[0], current[1])
    visual = add_tenth(scene, source_body, SECOND_PRICE, "두 번째 상승")
    change_equation(scene, state["calc"], "11,000 + 1,100 = 12,100", run_time=0.8)
    scene.wait(0.7)
    change_equation(scene, state["calc"], "11,000 × 1.1 = 12,100")
    scene.wait(1.6)
    return {"title": title, "source": current, "current": visual["result"],
            "guides": visual["guides"], "piece": visual["piece"],
            "note": state["note"], "calc": state["calc"]}


def repeated_multiplication(scene, state):
    title = state["title"]
    new_title = label("같은 배율을 두 번 곱했다", size=43).to_edge(UP, buff=0.38)
    first = price_bar(START_PRICE, -4.1, caption="시작")
    scene.play(Transform(title, new_title), FadeOut(state["guides"]),
               FadeOut(state["piece"]), FadeOut(state["note"]),
               state["source"].animate.shift(RIGHT * 2.5),
               state["current"].animate.shift(RIGHT * 1.6),
               FadeIn(first), run_time=1.25)
    scene.wait(0.5)
    change_equation(scene, state["calc"], "10,000 × 1.1 × 1.1 = 12,100",
                    size=43, run_time=1.1)
    scene.play(Circumscribe(state["calc"], color=GOLD, time_width=0.8), run_time=1.1)
    scene.wait(0.6)
    change_equation(scene, state["calc"], "10,000 × 1.1² = 12,100",
                    size=46, run_time=1.1)
    scene.wait(1.5)
    return {"title": title, "bars": VGroup(first, state["source"], state["current"]),
            "calc": state["calc"]}


def generalization(scene, state):
    title = state["title"]
    new_title = label("숫자에 이름을 붙이면 공식이 된다", size=42).to_edge(UP, buff=0.38)
    scene.play(Transform(title, new_title), FadeOut(state["bars"]), run_time=0.8)
    meanings = VGroup(
        label("처음 가격 10,000원  →  P₀", size=34, color=PRICE),
        label("상승률 10%  →  r", size=34, color=GOLD),
        label("두 번 뒤 가격 12,100원  →  P₂", size=34, color=PRICE),
        label("반복 횟수  →  n", size=34),
    ).arrange(DOWN, aligned_edge=LEFT, buff=0.23).move_to([0, 0.5, 0])
    for meaning in meanings:
        scene.play(FadeIn(meaning, shift=UP * 0.1), run_time=0.65)
        scene.wait(0.3)
    change_equation(scene, state["calc"], "P₂ = P₀(1+r)²", size=57, run_time=1.2)
    scene.wait(0.8)
    change_equation(scene, state["calc"], "Pₙ = P₀(1+r)ⁿ", size=62, run_time=1.15)
    scene.play(Indicate(state["calc"], color=GOLD), run_time=0.9)
    footnote = label("실제 엔진에서는 날짜마다 변화율이 달라집니다.", size=28, color=MUTED)
    footnote.move_to([0, -3.55, 0])
    scene.play(FadeIn(footnote), run_time=0.7)
    scene.wait(3.5)
    black_stage = Rectangle(width=16, height=9, fill_color="#000000",
                            fill_opacity=1, stroke_width=0)
    scene.play(FadeOut(title), FadeOut(meanings), FadeOut(state["calc"]),
               FadeOut(footnote), FadeIn(black_stage), run_time=0.85)
    handoff = segmented_price_bar(START_PRICE, FIRST_PRICE - START_PRICE, 0,
                                  caption="이어지는 가격")
    scene.play(FadeIn(handoff), run_time=0.75)
    scene.wait(1.5)


def static_start(scene, phase):
    """Prepare prior visual state for an independently rendered phase."""
    title = label("주가는 왜 곱하기로 변할까?", size=45).to_edge(UP, buff=0.38)
    if phase == 2:
        bar = price_bar(START_PRICE, 0, caption="처음 가격")
        baseline = Line([-1.4, BASE_Y, 0], [1.4, BASE_Y, 0], color=MUTED)
        scene.add(title, bar, baseline)
        return {"title": title, "bar": bar, "baseline": baseline}
    if phase == 3:
        old = price_bar(START_PRICE, SOURCE_X, caption="처음 가격")
        full = price_bar(FIRST_PRICE, RESULT_X, caption="한 칸을 더한 가격")
        base = price_bar(START_PRICE, RESULT_X, caption="")[0]
        gain = tenth_piece(base).move_to([RESULT_X, base.get_top()[1] + base.height / 20, 0])
        current = VGroup(base, gain, full[1], full[2])
        guides, piece = tenth_guides(old[0]), tenth_piece(old[0])
        note, calc = caption("10,000원의 한 칸은 1,000원"), equation("10,000 × 1.1 = 11,000")
        scene.add(title, old, current, guides, piece, note, calc)
        return {"title": title, "source": old, "current": current,
                "guides": guides, "piece": piece, "note": note, "calc": calc}
    if phase == 4:
        source = price_bar(FIRST_PRICE, SOURCE_X, caption="한 칸을 더한 가격")
        target = price_bar(SECOND_PRICE, RESULT_X, caption="두 번째 상승")
        base = price_bar(FIRST_PRICE, RESULT_X, caption="")[0]
        gain = tenth_piece(base).move_to([RESULT_X, base.get_top()[1] + base.height / 20, 0])
        current = VGroup(base, gain, target[1], target[2])
        guides, piece = tenth_guides(source[0]), tenth_piece(source[0])
        note, calc = caption("11,000원의 한 칸은 1,100원"), equation("11,000 × 1.1 = 12,100")
        scene.add(title, source, current, guides, piece, note, calc)
        return {"title": title, "source": source, "current": current,
                "guides": guides, "piece": piece, "note": note, "calc": calc}
    bars = VGroup(price_bar(START_PRICE, -4.1, caption="시작"),
                  price_bar(FIRST_PRICE, 0, caption="한 칸을 더한 가격"),
                  price_bar(SECOND_PRICE, 4.1, caption="두 번째 상승"))
    calc = equation("10,000 × 1.1² = 12,100", size=46)
    scene.add(title, bars, calc)
    return {"title": title, "bars": bars, "calc": calc}


class Scene01StartingPrice(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        opening(self)
        self.wait(1)


class Scene02FirstRise(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        first_rise(self, static_start(self, 2))


class Scene03NewBase(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        second_rise(self, static_start(self, 3))


class Scene04RepeatedMultiplication(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        repeated_multiplication(self, static_start(self, 4))


class Scene05Generalization(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        generalization(self, static_start(self, 5))


class Chapter01Full(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        state = opening(self)
        state = first_rise(self, state)
        state = second_rise(self, state)
        state = repeated_multiplication(self, state)
        generalization(self, state)
