import pytest

from presentation.components.number_format import (
    format_error,
    format_tolerance,
    format_value,
)


@pytest.mark.parametrize(
    "tolerance, expected",
    [
        (1e-1, "0.1"),
        (1e-3, "0.001"),
        (1e-6, "0.000001"),
        (1e-12, "0.000000000001"),
    ],
)
def test_format_tolerance_has_no_exponent(tolerance, expected):
    assert format_tolerance(tolerance) == expected


@pytest.mark.parametrize(
    "tolerance, expected",
    [
        (1e-1, "10"),
        (1e-2, "1"),
        (1e-4, "0.01"),
        (1e-6, "0.0001"),
    ],
)
def test_format_tolerance_as_percent(tolerance, expected):
    assert format_tolerance(tolerance, as_percent=True) == expected


@pytest.mark.parametrize(
    "error, expected",
    [
        (8.731e-07, "0.0000008731"),
        (2.2727, "2.273"),
        (0.5, "0.5"),
        (0.0, "0"),
    ],
)
def test_format_error_has_no_exponent(error, expected):
    result = format_error(error)

    assert result == expected
    assert "e" not in result.lower()


def test_format_error_as_percent():
    assert format_error(0.01234, as_percent=True) == "1.234"


def test_huge_errors_are_capped():
    assert format_error(2.7e24) == "> 1000000000"
    assert format_error(1e8) != "> 1000000000"
    # El porcentaje se compara ya multiplicado por 100
    assert format_error(2e7, as_percent=True) == "> 1000000000"


@pytest.mark.parametrize(
    "value, expected",
    [
        (1.0, "1.000000"),
        (-0.0078, "-0.007800"),
        (1.234567891, "1.234568"),
        (5e9, "> 1000000000"),
        (-5e9, "< -1000000000"),
        (2.7e24, "> 1000000000"),
    ],
)
def test_format_value(value, expected):
    assert format_value(value) == expected
    assert "e" not in format_value(value).lower()


def test_format_tolerance_text():
    from presentation.components.number_format import format_tolerance_text

    assert format_tolerance_text(1e-6, relative=False) == "0.000001 (error absoluto)"
    assert format_tolerance_text(1e-6, relative=True) == "0.0001 % (error relativo)"


def test_tiny_errors_are_shown_as_below_the_floor():
    assert format_error(2.2e-16) == "< 0.000000000001"
    assert format_error(0.0) == "0"
    assert format_error(1e-11) != "< 0.000000000001"
