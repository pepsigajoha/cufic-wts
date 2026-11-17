"""Check the numerical claims drawn as bars in Chapter 03."""

from math import e, exp

from scenes.chapter03.natural_e import RESULT_COUNTS, growth


def test_values_and_shrinking_gains():
    values = [growth(n) for n in RESULT_COUNTS]
    assert values[0] == 2
    assert values[1] == 2.25
    assert abs(values[-1] - 2.71814593) < 0.00000001
    gains = [b - a for a, b in zip(values, values[1:])]
    assert all(gains[i] > gains[i + 1] > 0 for i in range(len(gains) - 1))
    assert abs(gains[-1] - 0.00357844) < 0.00000001
    assert abs(values[-1] - e) < 0.0002
    for rate in (0.5, 1, 2):
        assert abs(growth(10_000_000, rate) - exp(rate)) < 0.00001


if __name__ == "__main__":
    test_values_and_shrinking_gains()
