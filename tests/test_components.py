from unittest.mock import MagicMock, patch

import pytest

from yt_quick_insights.frontend import components


@pytest.mark.parametrize("file_format", [".txt", ".md"])
def test_download_file_name(file_format):
    col1, col2 = MagicMock(), MagicMock()
    col2.radio.return_value = file_format

    with patch.object(components.st, "columns", return_value=(col1, col2)):
        components.download_summary_btn("Summary", unique_key="test")

    file_name = col1.download_button.call_args.kwargs["file_name"]
    assert file_name == f"youtube_insights{file_format}"
