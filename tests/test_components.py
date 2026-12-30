from unittest.mock import MagicMock, patch

import pytest
from langchain_community.callbacks import OpenAICallbackHandler

from yt_quick_insights.frontend import components
from yt_quick_insights.frontend.caching import VideoResult
from yt_quick_insights.youtube_transcript import FALLBACK_TITLE


@pytest.mark.parametrize("file_format", [".txt", ".md"])
@pytest.mark.parametrize(
    "title, expected", [("", "youtube_insights"), ("video_title", "video_title")]
)
def test_download_file_name(file_format, title, expected):
    col1, col2 = MagicMock(), MagicMock()
    col2.radio.return_value = file_format

    with patch.object(components.st, "columns", return_value=(col1, col2)):
        components.download_summary_btn("Summary", unique_key="test", file_name=title)

    file_name = col1.download_button.call_args.kwargs["file_name"]
    assert file_name == f"{expected}{file_format}"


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
        components.show_cost_and_token_usage(cb, "unknown-model")

    assert expected in col2.warning.call_args.args[0]


def test_cost_display_uses_own_prices():
    cb = OpenAICallbackHandler()
    cb.prompt_tokens, cb.completion_tokens, cb.total_tokens = 10_000, 1_000, 11_000
    col1, col2 = MagicMock(), MagicMock()

    with patch.object(components.st, "columns", return_value=(col1, col2)):
        components.show_cost_and_token_usage(cb, "gpt-6-luna")

    assert "**$0.0015**" in col2.warning.call_args.args[0]


@pytest.mark.parametrize(
    "title, header, download, file_name",
    [
        (
            "[Part 1] Save $5 & $10?",
            r"\[Part 1\] Save \$5 & \$10?",
            "[Part 1] Save $5 & $10?",
            "part_1_save_5_10",
        ),
        (FALLBACK_TITLE, "YouTube Video", "YouTube Video", "youtube_video"),
    ],
)
def test_video_result_shows_and_downloads_title(title, header, download, file_name):
    result = VideoResult(title, "https://link", "Summary")
    container = MagicMock()

    with (
        patch.object(components.st, "container", return_value=container),
        patch.object(components, "download_summary_btn") as mock_download,
    ):
        components.display_video_result(result, unique_key="test")

    assert container.markdown.call_args_list[0].args[0] == f"# [{header}](https://link)"
    assert mock_download.call_args.args[0] == f"# {download}\n\nhttps://link\n\nSummary"
    assert mock_download.call_args.kwargs["file_name"] == file_name
