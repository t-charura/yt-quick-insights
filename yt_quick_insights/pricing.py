import re
from typing import NamedTuple, Optional


class ModelPrice(NamedTuple):
    """Price of a model in USD per 1M tokens."""

    input: float
    cached_input: float
    output: float


# Standard prices from https://developers.openai.com/api/docs/pricing (December 2026).
# Models without a discount for cached input use their normal input price for it.
MODEL_PRICES = {
    "gpt-6.3-astra": ModelPrice(8.00, 0.40, 40.00),
    "gpt-6.2-astra": ModelPrice(8.00, 0.40, 40.00),
    "gpt-6-astra": ModelPrice(10.00, 1.00, 50.00),
    "gpt-6.2-sol": ModelPrice(2.00, 0.10, 10.00),
    "gpt-6.1-sol": ModelPrice(2.00, 0.10, 10.00),
    "gpt-6-sol": ModelPrice(2.00, 0.20, 10.00),
    "gpt-6.1-terra": ModelPrice(1.00, 0.05, 5.00),
    "gpt-6-luna": ModelPrice(0.10, 0.01, 0.50),
    "gpt-5.6-sol": ModelPrice(5.00, 0.50, 30.00),
    "gpt-5.6-terra": ModelPrice(2.00, 0.20, 12.00),
    "gpt-5.6-luna": ModelPrice(0.20, 0.02, 1.20),
    "gpt-5.5": ModelPrice(5.00, 0.50, 30.00),
    "gpt-5.5-pro": ModelPrice(30.00, 30.00, 180.00),
    "gpt-5.4": ModelPrice(2.50, 0.25, 15.00),
    "gpt-5.4-pro": ModelPrice(30.00, 30.00, 180.00),
    "gpt-5.4-mini": ModelPrice(0.75, 0.075, 4.50),
    "gpt-5.4-nano": ModelPrice(0.20, 0.02, 1.25),
    "gpt-5.2": ModelPrice(1.75, 0.175, 14.00),
    "gpt-5.2-pro": ModelPrice(21.00, 21.00, 168.00),
    "gpt-5.1": ModelPrice(1.25, 0.125, 10.00),
    # No longer on the pricing page, taken from LangChain's price table
    "gpt-5": ModelPrice(1.25, 0.125, 10.00),
    "gpt-5-mini": ModelPrice(0.25, 0.025, 2.00),
    "gpt-5-nano": ModelPrice(0.05, 0.005, 0.40),
}


def calculate_cost(
    model_name: str, input_tokens: int, cached_input_tokens: int, output_tokens: int
) -> Optional[float]:
    """
    Estimate the cost of model calls from their token usage.

    Surcharges for cache writes and for requests above 272,000 input tokens are not included.

    Args:
        model_name: OpenAI model name, with or without a date suffix, e.g. "gpt-5-mini-2025-08-07"
        input_tokens: Number of input tokens, including the cached ones
        cached_input_tokens: Number of input tokens read from OpenAI's cache
        output_tokens: Number of output tokens

    Returns:
        The cost in USD, or None if the price of the model is unknown
    """
    price = MODEL_PRICES.get(re.sub(r"-\d{4}-\d{2}-\d{2}$", "", model_name))
    if price is None:
        return None

    return (
        (input_tokens - cached_input_tokens) * price.input
        + cached_input_tokens * price.cached_input
        + output_tokens * price.output
    ) / 1_000_000
