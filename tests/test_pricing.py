import pytest

from yt_quick_insights.config import Settings
from yt_quick_insights.pricing import MODEL_PRICES, calculate_cost


@pytest.mark.parametrize(
    "model_name, cached_input_tokens, expected",
    [
        ("gpt-6-luna", 0, 0.60),
        ("gpt-6-luna", 500_000, 0.555),
        ("gpt-5-mini-2025-08-07", 0, 2.25),
        ("gpt-5.5-pro", 500_000, 210.0),  # No discount for cached input
    ],
)
def test_calculate_cost(model_name, cached_input_tokens, expected):
    cost = calculate_cost(model_name, 1_000_000, cached_input_tokens, 1_000_000)

    assert cost == pytest.approx(expected)


def test_unknown_model_has_no_cost():
    assert calculate_cost("unknown-model", 1000, 0, 1000) is None


def test_default_model_has_a_price():
    assert Settings.model_fields["OPENAI_MODEL_NAME"].default in MODEL_PRICES
