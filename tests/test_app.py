from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from yt_quick_insights.config import settings

VIDEO_INSIGHTS, DEEP_DIVE = 0, 1


def submit_form(form: int, api_key: str) -> AppTest:
    """Fill in one of the two forms on the video page and submit it."""
    app = AppTest.from_file(str(settings.STREAMLIT_APP), default_timeout=30).run()
    urls = [i for i in app.text_input if i.label == "YouTube Video URL"]
    api_keys = [i for i in app.text_input if i.label == "OpenAI API Key"]
    urls[form].set_value("https://www.youtube.com/watch?v=VIDEO_ID")
    api_keys[form].set_value(api_key)
    return app.button[form].click().run()


@pytest.mark.parametrize("form", [VIDEO_INSIGHTS, DEEP_DIVE])
def test_missing_transcript_shows_error(form):
    with patch("yt_quick_insights.youtube_transcript.YoutubeLoader") as mock_loader:
        mock_loader.from_youtube_url.return_value.load.return_value = []
        app = submit_form(form, api_key="test-key")

    assert not app.exception
    assert "does not have a transcript" in app.error[0].value


@pytest.mark.parametrize("form", [VIDEO_INSIGHTS, DEEP_DIVE])
def test_missing_api_key_shows_error(form, monkeypatch):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", None)
    with patch(
        "yt_quick_insights.youtube_transcript.YoutubeTranscript.download_from_url",
        return_value=("Test Title", "Test Content"),
    ):
        app = submit_form(form, api_key="")

    assert not app.exception
    assert "No API key provided" in app.error[0].value
