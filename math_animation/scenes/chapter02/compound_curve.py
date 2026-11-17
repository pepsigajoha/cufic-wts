"""Chapter 02: fixed won additions versus a fixed percentage."""

from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Circumscribe, Create, Dot, FadeIn,
    FadeOut, Indicate, LaggedStart, Line, Rectangle, ReplacementTransform,
    Scene, Transform, TransformFromCopy, VGroup,
)

from components.formulas import formula
from components.compounding_bridge import bridge_bar, bridge_view
from components.stock_chart import BAR_SCALE, price_bar, segmented_price_bar, tenth_piece
from components.theme import GOLD, MUTED, PRICE, RISE, label

BLACK = "#000000"
GRID = "#434B55"
LOSS = "#85B9FF"
START = 10_000
STEP_WON = 1_000
RATE = 0.10
STEPS = range(5)
FIXED = [START + n * STEP_WON for n in STEPS]
COMPOUND = [round(START * (1 + RATE) ** n) for n in STEPS]


def heading(message, size=43):
    return label(message, size=size).to_edge(UP, buff=0.32)


def bottom(message, size=39):
    return formula(message, size=size).move_to([0, -3.18, 0])


def change(scene, current, target, duration=0.9):
    scene.play(FadeOut(current), run_time=duration * 0.45)
    current.become(target)
    scene.play(FadeIn(current), run_time=duration * 0.55)


def phase1(scene):
    scene.camera.background_color = BLACK
    title = heading("방금 만든 11,000원에서 계속")
    start = segmented_price_bar(START, STEP_WON, 0, caption="이어지는 가격")
    old_body, old_gain = start[0], start[1]
    scene.add(start)
    scene.play(FadeIn(title), run_time=1.0)
    scene.wait(1.2)

    fixed = price_bar(FIXED[1], -3, caption="매번 1,000원", color=MUTED)
    compound = price_bar(COMPOUND[1], 3, caption="매번 10%", color=PRICE)
    fixed_rule = label("같은 금액", size=32, color=MUTED).move_to([-3, 2.12, 0])
    compound_rule = label("현재 가격의 10%", size=32, color=PRICE).move_to([3, 2.12, 0])
    scene.play(
        TransformFromCopy(VGroup(old_body, old_gain), fixed[0]),
        TransformFromCopy(VGroup(old_body, old_gain), compound[0]),
        FadeIn(fixed[1:]), FadeIn(compound[1:]),
        FadeIn(fixed_rule), FadeIn(compound_rule), run_time=1.5,
    )
    scene.play(FadeOut(start), run_time=0.4)
    note = bottom("같은 11,000원 · 다른 다음 한 걸음", size=35)
    scene.play(FadeIn(note), run_time=0.8)
    scene.wait(1.5)
    return {"title": title, "fixed": fixed, "compound": compound,
            "rules": VGroup(fixed_rule, compound_rule),
            "math": note}


def phase2(scene, state):
    change(scene, state["title"], heading("같은 막대에 다른 크기의 조각을 붙이면"))
    scene.play(FadeOut(state["math"]), run_time=0.45)
    fixed, compound = state["fixed"], state["compound"]
    source_tenth = tenth_piece(compound[0])
    scene.play(FadeIn(source_tenth), run_time=0.65)
    fixed_gain = Rectangle(
        width=fixed[0].width, height=STEP_WON * BAR_SCALE,
        fill_color=MUTED, fill_opacity=1, stroke_width=0,
    ).move_to([-3, fixed[0].get_top()[1] + STEP_WON * BAR_SCALE / 2, 0])
    compound_gain_amount = COMPOUND[2] - COMPOUND[1]
    compound_gain = Rectangle(
        width=compound[0].width, height=compound_gain_amount * BAR_SCALE,
        fill_color=RISE, fill_opacity=1, stroke_width=0,
    ).move_to([3, compound[0].get_top()[1] + compound_gain_amount * BAR_SCALE / 2, 0])
    scene.play(FadeIn(fixed_gain, shift=UP * 0.25),
               TransformFromCopy(source_tenth, compound_gain), run_time=1.2)
    scene.play(FadeOut(source_tenth), run_time=0.4)
    fixed_new = price_bar(FIXED[2], -3, caption="매번 1,000원", color=MUTED)
    compound_new = price_bar(COMPOUND[2], 3, caption="매번 10%", color=PRICE)
    scene.play(Transform(fixed[1], fixed_new[1]), Transform(compound[1], compound_new[1]),
               run_time=0.75)
    scene.wait(0.8)

    # The small difference on the full price bars becomes legible in a gain-only inset.
    zoom_note = label("증가분만 크게 비교", size=27, color=MUTED).move_to([0, -2.13, 0])
    gain_left = Rectangle(width=2.4, height=0.24, fill_color=MUTED,
                          fill_opacity=1, stroke_width=0).move_to([-3, -2.72, 0])
    gain_right_base = Rectangle(width=2.4, height=0.24, fill_color=PRICE,
                                fill_opacity=1, stroke_width=0).move_to([3, -2.72, 0])
    extra = Rectangle(width=0.24, height=0.24, fill_color=RISE,
                      fill_opacity=1, stroke_width=0)
    extra.next_to(gain_right_base, RIGHT, buff=0)
    gain_labels = VGroup(
        label("+1,000원", size=28, color=MUTED).next_to(gain_left, UP, buff=0.13),
        label("+1,100원", size=28, color=RISE).next_to(gain_right_base, UP, buff=0.13),
        label("추가 100원", size=30, color=GOLD).move_to([0, -2.72, 0]),
    )
    scene.play(FadeIn(zoom_note), FadeIn(gain_left), FadeIn(gain_right_base),
               FadeIn(extra), FadeIn(gain_labels), run_time=0.95)
    scene.wait(2.3)
    state["inset"] = VGroup(zoom_note, gain_left, gain_right_base, extra, gain_labels)
    fixed.add(fixed_gain)
    compound.add(compound_gain)
    return state


def make_graph():
    axes = Axes(
        x_range=[0, 4, 1], y_range=[0, 15_000, 5_000],
        x_length=9, y_length=3.35, tips=False,
        axis_config={"color": GRID, "stroke_width": 2},
    ).move_to([0, -0.2, 0])
    grid = VGroup(
        *[Line(axes.c2p(n, 0), axes.c2p(n, 15_000),
               color=GRID, stroke_width=2, stroke_opacity=0.75).set_z_index(-2)
          for n in range(1, 5)],
        *[Line(axes.c2p(0, value), axes.c2p(4, value),
               color=GRID, stroke_width=2, stroke_opacity=0.75).set_z_index(-2)
          for value in (5_000, 10_000, 15_000)],
    )
    ticks = VGroup(*[
        label(str(n), size=26, color=MUTED).move_to(axes.c2p(n, 0) + DOWN * 0.35)
        for n in STEPS
    ])
    y_ticks = VGroup(*[
        label(f"{value:,}", size=22, color=MUTED)
        .next_to(axes.c2p(0, value), LEFT, buff=0.18)
        for value in (0, 5_000, 10_000, 15_000)
    ])
    labels = VGroup(
        ticks, y_ticks,
        label("반복 횟수", size=26, color=MUTED).move_to([0, -2.60, 0]),
        label("가격(원)", size=25, color=MUTED).move_to([-6.2, 0.35, 0]),
    )
    return axes, grid, labels


def chart_bar(axes, n, value, color, offset=0):
    """A price bar on the same zero baseline and scale as the line graph."""
    bottom_y = axes.c2p(n, 0)[1]
    top_y = axes.c2p(n, value)[1]
    bar = Rectangle(width=0.26, height=top_y - bottom_y,
                    fill_color=color, fill_opacity=0.65, stroke_width=0)
    bar.move_to([axes.c2p(n, 0)[0] + offset, (bottom_y + top_y) / 2, 0])
    return bar


def phase3(scene, state):
    change(scene, state["title"], heading("완성된 막대가 그래프의 점이 됩니다"))
    axes, grid, axis_labels = make_graph()
    fixed_dots = [Dot(axes.c2p(n, FIXED[n]), radius=0.085, color=MUTED).set_z_index(2)
                  for n in STEPS]
    compound_dots = [Dot(axes.c2p(n, COMPOUND[n]), radius=0.085, color=PRICE).set_z_index(3)
                     for n in STEPS]
    scene.play(FadeOut(state["rules"]), FadeOut(state["inset"]), run_time=0.55)
    slim_fixed = chart_bar(axes, 2, FIXED[2], MUTED, -0.16)
    slim_compound = chart_bar(axes, 2, COMPOUND[2], PRICE, 0.16)
    scene.play(ReplacementTransform(VGroup(state["fixed"][0], state["fixed"][3]),
                                    slim_fixed),
               ReplacementTransform(VGroup(state["compound"][0],
                                           state["compound"][3]), slim_compound),
               FadeOut(state["fixed"][1]), FadeOut(state["fixed"][2]),
               FadeOut(state["compound"][1]), FadeOut(state["compound"][2]),
               run_time=1.3)
    scene.play(FadeIn(grid), Create(axes), FadeIn(axis_labels), run_time=0.8)
    change(scene, state["title"], heading("이 막대의 꼭대기가 가격입니다"), 0.8)
    # Keep each existing 12,000/12,100 won bar until its own top dot is visible.
    for slim, dot in (
        (slim_fixed, fixed_dots[2]),
        (slim_compound, compound_dots[2]),
    ):
        scene.play(Indicate(slim, color=GOLD), run_time=0.8)
        scene.play(FadeIn(dot, scale=1.7), run_time=0.65)
        scene.play(FadeOut(slim), run_time=0.65)
        scene.wait(0.35)
    for n in (0, 1, 3, 4):
        pair = VGroup(chart_bar(axes, n, FIXED[n], MUTED, -0.16),
                      chart_bar(axes, n, COMPOUND[n], PRICE, 0.16))
        scene.play(FadeIn(pair), run_time=0.45)
        scene.play(FadeIn(fixed_dots[n]), FadeIn(compound_dots[n]),
                   run_time=0.45)
        scene.play(FadeOut(pair), run_time=0.45)
    change(scene, state["title"], heading("막대는 사라지고 꼭대기 점만 남았습니다"), 0.8)
    scene.wait(1.0)
    change(scene, state["title"], heading("점 사이를 굵은 실선으로 이어 보면"), 0.8)
    legend = VGroup(
        label("매번 +1,000원", size=28, color=MUTED),
        label("현재 가격의 +10%", size=28, color=PRICE),
    ).arrange(RIGHT, buff=0.8).move_to([0, 2.25, 0])
    scene.play(FadeIn(legend), run_time=0.5)
    lines = VGroup()
    for n in range(1, 5):
        fixed_line = Line(axes.c2p(n - 1, FIXED[n - 1]), axes.c2p(n, FIXED[n]),
                          color=MUTED, stroke_width=8).set_z_index(0)
        compound_line = Line(axes.c2p(n - 1, COMPOUND[n - 1]),
                             axes.c2p(n, COMPOUND[n]), color=PRICE,
                             stroke_width=6).set_z_index(1)
        lines.add(fixed_line, compound_line)
        scene.play(Create(fixed_line), Create(compound_line), run_time=0.75)
        if n == 3:
            note = bottom("세 번 뒤: 13,000원 / 13,310원", size=35)
            scene.play(FadeIn(note), run_time=0.5)
            scene.wait(0.7)
        elif n == 4:
            change(scene, note, bottom("네 번 뒤: 차이 641원", size=38), 0.65)
    end_values = VGroup(
        label("14,000", size=28, color=MUTED).next_to(fixed_dots[4], RIGHT + DOWN, buff=0.13),
        label("14,641", size=28, color=PRICE).next_to(compound_dots[4], RIGHT + UP, buff=0.13),
    )
    scene.play(FadeIn(end_values), run_time=0.65)
    scene.wait(1.8)
    chart = VGroup(grid, axes, axis_labels, lines, *fixed_dots, *compound_dots)
    chart.add(end_values)
    return {"title": state["title"], "chart": chart, "legend": legend, "note": note}


def phase4(scene, state):
    change(scene, state["title"], heading("더해지는 원은 달라도 배율은 같습니다"))
    scene.play(FadeOut(state["legend"]), FadeOut(state["note"]),
               state["chart"].animate.scale(0.70).move_to([0, 0.72, 0]), run_time=1.15)
    positions = [-5.3, -2.65, 0, 2.65, 5.3]
    numbers = VGroup(*[
        label(f"{value:,}", size=33, color=PRICE).move_to([x, -1.5, 0])
        for x, value in zip(positions, COMPOUND)
    ])
    multipliers = VGroup(*[
        label("×1.1", size=27, color=GOLD).move_to([(positions[i] + positions[i + 1]) / 2,
                                                    -1.95, 0])
        for i in range(4)
    ])
    scene.play(LaggedStart(*[FadeIn(number) for number in numbers], lag_ratio=0.22),
               run_time=1.7)
    scene.play(LaggedStart(*[FadeIn(item) for item in multipliers], lag_ratio=0.24),
               run_time=1.45)
    scene.wait(1.2)
    result = bottom("14,641 ÷ 10,000 = 1.4641", size=39)
    scene.play(FadeIn(result), run_time=0.7)
    scene.wait(1.3)
    change(scene, result, bottom("1.1⁴ = 1.4641", size=43), 0.95)
    scene.wait(0.6)
    change(scene, result, bottom("Pₙ / P₀ = (1+r)ⁿ", size=48), 1.1)
    condition = label("r이 매번 같을 때", size=26, color=MUTED).move_to([0, -2.55, 0])
    scene.play(FadeIn(condition), Circumscribe(result, color=GOLD, time_width=0.8),
               run_time=1.05)
    scene.wait(2.0)
    return {"title": state["title"], "chart": state["chart"], "numbers": numbers,
            "multipliers": multipliers, "result": result, "condition": condition}


def phase_bridge(scene, state):
    frame = bridge_view()
    scene.play(FadeOut(state["title"]), FadeOut(state["chart"]),
               FadeOut(state["numbers"]), FadeOut(state["multipliers"]),
               FadeOut(state["result"]), FadeOut(state["condition"]),
               run_time=0.8)
    scene.play(FadeIn(frame[0]), FadeIn(frame[1]), run_time=0.7)
    left_start = bridge_bar(10_000, -3.1, "한 번에 +100%")
    right_start = bridge_bar(10_000, 3.1, "두 번에 +50%씩")
    scene.play(FadeIn(left_start), FadeIn(right_start), run_time=0.8)
    scene.play(Transform(left_start, frame[2]), FadeIn(frame[4]), run_time=1.3)
    scene.wait(0.6)
    middle = bridge_bar(15_000, 3.1, "두 번에 +50%씩")
    scene.play(Transform(right_start, middle), run_time=0.9)
    scene.play(Transform(right_start, frame[3]), FadeIn(frame[5]), run_time=1.1)
    scene.wait(0.8)
    scene.play(FadeIn(frame[6]), run_time=0.75)
    scene.wait(2.3)


def phase5(scene, state):
    change(scene, state["title"], heading("10% 내렸다가 10% 오르면?"))
    scene.play(FadeOut(state["chart"]), FadeOut(state["numbers"]),
               FadeOut(state["multipliers"]), FadeOut(state["result"]),
               FadeOut(state["condition"]), run_time=0.8)
    first = price_bar(10_000, -3.5, caption="출발")
    down = price_bar(9_000, 0, caption="10% 하락")
    result = price_bar(9_900, 3.5, caption="10% 상승")
    for bar in (first, down, result):
        bar.remove(bar[2])
    scene.play(FadeIn(first), run_time=0.8)
    scene.play(TransformFromCopy(first[0], down[0]), FadeIn(down[1:]), run_time=1.15)
    scene.wait(0.9)
    recovered_base = price_bar(9_000, 3.5, caption="")[0]
    gained = Rectangle(width=recovered_base.width, height=900 * BAR_SCALE,
                       fill_color=RISE, fill_opacity=1, stroke_width=0)
    gained.move_to([3.5, recovered_base.get_top()[1] + gained.height / 2, 0])
    scene.play(TransformFromCopy(down[0], recovered_base), run_time=1.0)
    scene.play(FadeIn(gained, shift=UP * 0.22), FadeIn(result[1:]), run_time=0.85)
    scene.wait(0.8)

    lost_strip = Rectangle(width=2.5, height=0.22, fill_color=LOSS,
                           fill_opacity=1, stroke_width=0).move_to([-2.7, -2.35, 0])
    found_strip = Rectangle(width=2.25, height=0.22, fill_color=RISE,
                            fill_opacity=1, stroke_width=0).move_to([2.7, -2.35, 0])
    strip_labels = VGroup(
        label("잃은 1,000원", size=29, color=LOSS).next_to(lost_strip, UP, buff=0.14),
        label("다시 얻은 900원", size=29, color=RISE).next_to(found_strip, UP, buff=0.14),
        label("100원 부족", size=30, color=GOLD).move_to([0, -2.30, 0]),
    )
    scene.play(FadeIn(lost_strip), FadeIn(found_strip), FadeIn(strip_labels), run_time=0.85)
    ending = bottom("10,000 × 0.9 × 1.1 = 9,900", size=42)
    scene.play(FadeIn(ending), run_time=0.8)
    scene.wait(2.7)


PHASES = (phase1, phase2, phase3, phase4, phase5)


def run_chapter(scene, only=None, stop_at=None):
    state = None
    if only and only > 1:
        scene.next_section("준비", skip_animations=True)
    for index, phase in enumerate(PHASES, start=1):
        if index > (only or stop_at or len(PHASES)):
            break
        if only and index == only and index > 1:
            scene.next_section(f"장면 {index}", skip_animations=False)
        state = phase(scene) if index == 1 else phase(scene, state)
    return state


class Scene01InheritedPrice(Scene):
    def construct(self):
        run_chapter(self, 1)


class Scene02DifferentGain(Scene):
    def construct(self):
        run_chapter(self, 2)


class Scene03TwoPaths(Scene):
    def construct(self):
        run_chapter(self, 3)


class Scene04MultiplierPattern(Scene):
    def construct(self):
        run_chapter(self, 4)


class BonusLossRecovery(Scene):
    def construct(self):
        run_chapter(self, 5)


class Scene05BridgeQuestion(Scene):
    def construct(self):
        self.next_section("준비", skip_animations=True)
        state = run_chapter(self, stop_at=4)
        self.next_section("새 질문", skip_animations=False)
        phase_bridge(self, state)


class Chapter02Full(Scene):
    def construct(self):
        state = run_chapter(self, stop_at=4)
        phase_bridge(self, state)
