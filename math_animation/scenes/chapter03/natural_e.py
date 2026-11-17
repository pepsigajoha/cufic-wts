"""Chapter 03: a question about compounding frequency leads to e."""

from math import e

from manim import (
    DOWN, LEFT, RIGHT, UP, Circumscribe, Create, FadeIn, FadeOut,
    Indicate, Line, Rectangle, ReplacementTransform, Scene, Transform, VGroup,
)

from components.compounding_bridge import bridge_view
from components.formulas import formula
from components.theme import GOLD, MUTED, PRICE, RISE, TEXT, label

BLACK = "#000000"
GRID = "#434B55"
START = 10_000
PRICE_BOTTOM = -1.48
RESULT_COUNTS = (1, 2, 4, 12, 365, 10_000)
RESULT_X = (-4.95, -2.97, -0.99, 0.99, 2.97, 4.95)
RESULT_BASE = -1.45
RESULT_UNIT = 1.0  # one whole scene unit per one times the starting price


def growth(parts, rate=1.0):
    return (1 + rate / parts) ** parts


def heading(message):
    return label(message, size=40).to_edge(UP, buff=0.34)


def note(message, *, y=2.40, color=MUTED):
    return label(message, size=29, color=color).move_to([0, y, 0])


def equation(message, *, y=-2.91, size=40):
    return formula(message, size=size).move_to([0, y, 0])


def change(scene, current, target, duration=0.8):
    scene.play(FadeOut(current), run_time=duration * 0.45)
    current.become(target)
    scene.play(FadeIn(current), run_time=duration * 0.55)


def price_column(value, *, caption="", x=3.10):
    height = value / START
    body = Rectangle(width=1.38, height=height, fill_color=PRICE,
                     fill_opacity=0.95, stroke_width=0)
    body.move_to([x, PRICE_BOTTOM + height / 2, 0])
    amount = label(f"약 {round(value):,}원" if value != round(value)
                   else f"{round(value):,}원", size=33, color=PRICE)
    amount.next_to(body, UP, buff=0.15)
    caption_text = label(caption, size=27, color=MUTED).next_to(body, DOWN, buff=0.17)
    return VGroup(body, amount, caption_text)


def year_strip(parts, total_percent=100):
    left, width, y = -5.65, 5.10, 1.25
    cell_width = width / parts
    cells = VGroup(*[
        Rectangle(width=cell_width - 0.04, height=0.36, fill_color=RISE,
                  fill_opacity=0.85, stroke_width=0)
        .move_to([left + (index + 0.5) * cell_width, y, 0])
        for index in range(parts)
    ])
    markers = VGroup(*[
        Line([left + index * cell_width, y - 0.25, 0],
             [left + index * cell_width, y + 0.25, 0],
             color=MUTED, stroke_width=2)
        for index in range(parts + 1)
    ])
    rate = total_percent / parts
    labels = VGroup(*[
        label(f"+{rate:g}%", size=22 if parts == 4 else 27, color=TEXT)
        .move_to(cell.get_center()) for cell in cells
    ])
    year = label("같은 1년", size=29, color=MUTED)
    year.move_to([left + width / 2, y - 0.65, 0])
    return VGroup(cells, markers, labels, year)


def result_column(parts, x):
    value = growth(parts)
    height = RESULT_UNIT * value
    body = Rectangle(width=0.95, height=height, fill_color=PRICE,
                     fill_opacity=0.90, stroke_width=0)
    body.move_to([x, RESULT_BASE + height / 2, 0])
    value_text = label(f"{value:.4f}", size=25, color=PRICE)
    value_text.move_to([x, 1.87, 0])
    caption = label(f"{parts:,}회", size=25, color=MUTED)
    caption.move_to([x, -1.90, 0])
    return VGroup(body, value_text, caption)


def result_axis():
    left, right = -5.78, 5.73
    baseline = Line([left, RESULT_BASE, 0], [right, RESULT_BASE, 0],
                    color=MUTED, stroke_width=2)
    vertical = Line([left, RESULT_BASE, 0],
                    [left, RESULT_BASE + 3 * RESULT_UNIT, 0],
                    color=MUTED, stroke_width=2)
    ticks = VGroup()
    for multiple in (0, 1, 2, 2.5, 3):
        y = RESULT_BASE + multiple * RESULT_UNIT
        line = Line([left, y, 0], [right, y, 0], color=GRID,
                    stroke_width=1.5, stroke_opacity=0.70)
        text = label(f"{multiple:g}", size=20, color=MUTED)
        text.next_to([left, y, 0], LEFT, buff=0.13)
        ticks.add(line, text)
    return VGroup(ticks, baseline, vertical)


def phase1(scene):
    scene.camera.background_color = BLACK
    bridge = bridge_view()
    scene.add(bridge)
    scene.wait(2.0)
    difference = note("같은 연 비율, 두 결과는 2,500원 차이", y=1.63,
                      color=GOLD)
    scene.play(FadeIn(difference), run_time=0.7)
    scene.wait(2.0)
    scene.play(FadeOut(difference), run_time=0.45)
    return {"bridge": bridge}


def phase2(scene, state):
    old = state["bridge"]
    title = heading("두 번보다 더 자주 붙이면?")
    subtitle = note("같은 1년 · 같은 연 100%")
    timeline = year_strip(4)
    bar = price_column(START, caption="다시 10,000원")
    scene.play(FadeOut(VGroup(old[0], old[1], old[2], old[4], old[5], old[6])),
               ReplacementTransform(old[3], bar),
               FadeIn(title), FadeIn(subtitle), FadeIn(timeline), run_time=1.2)
    scene.play(Transform(bar, price_column(START, caption="다시 10,000원")),
               run_time=0.7)
    for step in range(1, 5):
        value = START * 1.25 ** step
        scene.play(Indicate(timeline[0][step - 1], color=GOLD),
                   Transform(bar, price_column(value, caption=f"{step} / 4칸")),
                   run_time=0.95)
    calculation = equation("10,000 × 1.25⁴ ≈ 24,414", y=-2.85, size=38)
    scene.play(FadeIn(calculation), run_time=0.7)
    scene.wait(1.5)

    change(scene, title, heading("더 많이 나누면 결과는?"))
    change(scene, subtitle, note("막대 높이는 모두 0배부터 같은 눈금"))
    axis = result_axis()
    results = VGroup(*[
        result_column(parts, x) for parts, x in zip(RESULT_COUNTS, RESULT_X)
    ])
    scene.play(FadeOut(timeline), FadeOut(calculation), FadeIn(axis),
               ReplacementTransform(bar, results[2]), run_time=1.2)
    scene.play(FadeIn(results[0]), FadeIn(results[1]), run_time=0.8)
    for index in (3, 4, 5):
        scene.play(FadeIn(results[index], shift=UP * 0.15), run_time=0.9)
        scene.wait(0.8)
    scene.wait(1.6)
    chart = VGroup(axis, results)
    return {"title": title, "subtitle": subtitle, "chart": chart,
            "axis": axis, "results": results}


def phase3(scene, state):
    change(scene, state["title"], heading("횟수를 늘릴 때 새로 얻는 높이"))
    scene.play(FadeOut(state["subtitle"]),
               state["chart"].animate.scale(0.65).move_to([0, 1.54, 0]),
               run_time=1.05)
    header = note("최종 배율의 추가 증가량", y=-0.25)
    scene.play(FadeIn(header), run_time=0.6)
    differences = [growth(b) - growth(a) for a, b in
                   zip(RESULT_COUNTS, RESULT_COUNTS[1:])]
    rows = VGroup()
    for index, (a, b, difference) in enumerate(zip(
            RESULT_COUNTS, RESULT_COUNTS[1:], differences)):
        y = -0.85 - index * 0.50
        left = label(f"{a:,}→{b:,}회", size=24, color=MUTED)
        left.move_to([-4.60, y, 0])
        width = difference / differences[0] * 4.0
        bar = Rectangle(width=width, height=0.22, fill_color=RISE,
                        fill_opacity=0.95, stroke_width=0)
        bar.move_to([-2.65 + width / 2, y, 0])
        value = label(f"+{difference:.4f}배", size=25, color=TEXT)
        value.move_to([3.55, y, 0])
        row = VGroup(left, bar, value)
        rows.add(row)
        scene.play(FadeIn(row), run_time=0.65)
        scene.wait(0.55)
    question = note("이 값은 결국 어디에 가까워질까?", y=-3.40, color=GOLD)
    scene.play(FadeIn(question), run_time=0.75)
    scene.wait(2.4)
    state.update({"header": header, "rows": rows, "question": question})
    return state


def phase4(scene, state):
    scene.play(FadeOut(state["rows"]), FadeOut(state["header"]),
               FadeOut(state["question"]), run_time=0.8)
    change(scene, state["title"], heading("어디에 가까워질까?"))
    scene.play(state["chart"].animate.scale(1 / 0.65).move_to([0, 0, 0]),
               run_time=1.0)
    # The axis is unchanged; only now reveal the mathematical limit.
    baseline = state["axis"][1]
    y = baseline.get_start()[1] + e * RESULT_UNIT
    line = Line([baseline.get_start()[0], y, 0],
                [baseline.get_end()[0], y, 0], color=GOLD, stroke_width=3)
    scene.play(Create(line), run_time=1.1)
    number = note("2.71828…", y=2.44, color=GOLD)
    scene.play(FadeIn(number), run_time=0.7)
    scene.wait(2.0)
    change(scene, state["title"], heading("가까워지는 숫자에 이름을 붙입니다"))
    change(scene, number, note("e ≈ 2.71828", y=2.44, color=GOLD), 0.9)
    scene.wait(1.0)
    identity = equation("(1+1/n)ⁿ → e", y=-2.90, size=45)
    scene.play(FadeIn(identity), run_time=0.8)
    scene.wait(2.2)
    state.update({"line": line, "number": number, "identity": identity})
    return state


def phase5(scene, state):
    change(scene, state["title"], heading("연 100%가 아니라 50%라면?"))
    scene.play(FadeOut(state["chart"]), FadeOut(state["line"]),
               FadeOut(state["number"]), FadeOut(state["identity"]),
               run_time=0.85)
    subtitle = note("연 100% = 1     →     연 50% = 0.5")
    timeline = year_strip(2, 50)
    bar = price_column(START, caption="10,000원부터")
    scene.play(FadeIn(subtitle), FadeIn(timeline), FadeIn(bar), run_time=0.85)
    for step in (1, 2):
        scene.play(Indicate(timeline[0][step - 1], color=GOLD),
                   Transform(bar, price_column(START * 1.25 ** step,
                                               caption=f"{step} / 2칸")),
                   run_time=1.0)
    calc = equation("50% ÷ 2 = 25%     10,000 × 1.25² = 15,625",
                    y=-2.85, size=33)
    scene.play(FadeIn(calc), run_time=0.75)
    scene.wait(1.8)
    four = year_strip(4, 50)
    scene.play(ReplacementTransform(timeline, four),
               Transform(bar, price_column(START * 1.125 ** 4,
                                           caption="네 번 나눠 붙임")),
               Transform(calc, equation("50% ÷ 4 = 12.5%", y=-2.85)),
               run_time=1.1)
    scene.wait(1.2)
    change(scene, subtitle, note("전체 연 비율의 크기를 x라고 부르면"))
    change(scene, calc, equation("x=0.5  →  (1+0.5/n)ⁿ", y=-2.85, size=40))
    scene.wait(1.1)
    change(scene, calc, equation("(1+x/n)ⁿ", y=-2.85, size=47))
    scene.wait(2.2)
    return {"title": state["title"], "subtitle": subtitle, "timeline": four,
            "bar": bar, "calc": calc}


def phase6(scene, state):
    change(scene, state["title"], heading("연 비율의 크기 x가 바뀌면?"))
    scene.play(FadeOut(state["subtitle"]), FadeOut(state["timeline"]),
               FadeOut(state["bar"]), FadeOut(state["calc"]), run_time=0.8)
    subtitle = note("많이 나누었을 때의 최종 배율 · 모두 0배부터")
    base_y, unit = -1.85, 0.46
    grid = VGroup()
    for tick in (0, 2, 4, 6, 8):
        y = base_y + tick * unit
        tick_line = Line([-5.4, y, 0], [5.4, y, 0], color=GRID,
                         stroke_width=1.4, stroke_opacity=0.7)
        tick_label = label(str(tick), size=21, color=MUTED)
        tick_label.next_to([-5.4, y, 0], LEFT, buff=0.15)
        grid.add(tick_line, tick_label)
    scene.play(FadeIn(subtitle), FadeIn(grid), run_time=0.8)
    rates = (0.5, 1.0, 2.0)
    xs = (-3.35, 0, 3.35)
    columns = VGroup()
    for rate, x in zip(rates, xs):
        value = growth(10_000_000, rate)
        height = value * unit
        body = Rectangle(width=1.55, height=height, fill_color=PRICE,
                         fill_opacity=0.9, stroke_width=0)
        body.move_to([x, base_y + height / 2, 0])
        value_label = label(f"{value:.4f}배", size=27, color=PRICE)
        value_label.next_to(body, UP, buff=0.16)
        name = label(f"x = {rate:g}", size=30, color=MUTED)
        name.move_to([x, -2.34, 0])
        column = VGroup(body, value_label, name)
        columns.add(column)
        scene.play(FadeIn(column), run_time=0.95)
        scene.wait(1.0)
    pattern = equation("x=1  →  e", y=-3.06, size=38)
    scene.play(FadeIn(pattern), run_time=0.7)
    scene.wait(1.3)
    change(scene, pattern, equation("2.718282 × 2.718282 ≈ 7.3891",
                                    y=-3.06, size=31))
    scene.wait(1.5)
    change(scene, pattern, equation("x=2  →  e×e = e²", y=-3.06, size=38))
    scene.wait(1.3)
    change(scene, pattern, equation("1.648721 × 1.648721 ≈ 2.7183",
                                    y=-3.06, size=31))
    scene.wait(1.5)
    change(scene, pattern, equation("x=0.5  →  √e = e^0.5", y=-3.06, size=38))
    scene.wait(1.5)
    change(scene, pattern, equation("(1+x/n)ⁿ → eˣ", y=-3.06, size=44), 1.0)
    scene.play(Circumscribe(pattern, color=GOLD, time_width=0.8),
               run_time=1.0)
    scene.wait(2.3)
    return {"title": state["title"], "subtitle": subtitle, "grid": grid,
            "columns": columns, "pattern": pattern}


def phase7(scene, state):
    change(scene, state["title"], heading("코드에서 쓰는 같은 값의 이름"))
    scene.play(FadeOut(state["subtitle"]), FadeOut(state["grid"]),
               FadeOut(state["columns"]), run_time=0.8)
    scene.play(state["pattern"].animate.move_to([0, 0.65, 0]), run_time=0.9)
    scene.wait(0.8)
    change(scene, state["pattern"], equation("eˣ = exp(x)", y=0.65, size=52), 1.0)
    same = note("exp(x)는 새 공식이 아니라 eˣ의 다른 표기", y=-0.15)
    scene.play(FadeIn(same), run_time=0.8)
    code = equation("priceSim.js:  가격 × Math.exp(x)", y=-1.60, size=33)
    meaning = note("여기서 x는 하루 변화량", y=-2.32)
    scene.play(FadeIn(code), FadeIn(meaning), run_time=0.9)
    scene.wait(2.0)


PHASES = (phase1, phase2, phase3, phase4, phase5, phase6, phase7)


def run_chapter(scene, only=None):
    state = None
    if only and only > 1:
        scene.next_section("준비", skip_animations=True)
    for index, phase in enumerate(PHASES, start=1):
        if only and index > only:
            break
        if only and index == only and index > 1:
            scene.next_section(f"장면 {index}", skip_animations=False)
        state = phase(scene) if index == 1 else phase(scene, state)


class Scene01InheritedQuestion(Scene):
    def construct(self):
        run_chapter(self, 1)


class Scene02MoreIntervals(Scene):
    def construct(self):
        run_chapter(self, 2)


class Scene03ShrinkingGains(Scene):
    def construct(self):
        run_chapter(self, 3)


class Scene04NameE(Scene):
    def construct(self):
        run_chapter(self, 4)


class Scene05WhatIsX(Scene):
    def construct(self):
        run_chapter(self, 5)


class Scene06ExponentPattern(Scene):
    def construct(self):
        run_chapter(self, 6)


class Scene07ExpNotation(Scene):
    def construct(self):
        run_chapter(self, 7)


class Chapter03Full(Scene):
    def construct(self):
        run_chapter(self)
