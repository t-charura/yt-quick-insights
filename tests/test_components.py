from unittest.mock import MagicMock, patch

import pytest
from langchain_community.callbacks import OpenAICallbackHandler

from yt_quick_insights.frontend import components


@pytest.mark.parametrize("file_format", [".txt", ".md"])
def test_download_file_name(file_format):
    col1, col2 = MagicMock(), MagicMock()
    col2.radio.return_value = file_format

    with patch.object(components.st, "columns", return_value=(col1, col2)):
        components.download_summary_btn("Summary", unique_key="test")

    file_name = col1.download_button.call_args.kwargs["file_name"]
    assert file_name == f"youtube_insights{file_format}"


@pytest.mark.parametrize(
    "total_tokens, total_cost, expected",
    [
        (1000, 0.0123, "**$0.0123**\n        - **1.23¢**"),
        (1000, 0.0, "Not available for this model"),
        (0, 0.0, "**$0.0000**"),  # Cached result, no request was made
    ],
)
def test_cost_display(total_tokens, total_cost, expected):
    cb = OpenAICallbackHandler()
    cb.total_tokens, cb.total_cost = total_tokens, total_cost
    col1, col2 = MagicMock(), MagicMock()

    with patch.object(components.st, "columns", return_value=(col1, col2)):
        components.show_cost_and_token_usage(cb)

    assert expected in col2.warning.call_args.args[0]
