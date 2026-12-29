from typing import Any
from unittest.mock import patch

import httpx
import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from openai import AuthenticationError, NotFoundError
from streamlit.testing.v1 import AppTest

from yt_quick_insights.config import settings
from yt_quick_insights.frontend.views.components import format_dropdown_label
from yt_quick_insights.task import ExtractionMethods

VIDEO_INSIGHTS, DEEP_DIVE = 0, 1
both_forms = pytest.mark.parametrize(
    "form", [VIDEO_INSIGHTS, DEEP_DIVE], ids=["video_insights", "deep_dive"]
)


class FailingChatModel(FakeListChatModel):
    """Chat model that raises an error instead of returning a response."""

    responses: list[str] = []
    model_name: str = "test-model"
    error: Any

    def _call(self, *args, **kwargs) -> str:
        raise self.error


@pytest.fixture
def mock_transcript():
    with patch(
        "yt_quick_insights.youtube_transcript.YoutubeTranscript.download_from_url",
        return_value=("Test Title", "Test Content"),
    ) as mock:
        yield mock


def submit_form(form: int, api_key: str = "test-key") -> AppTest:
    """Fill in one of the two forms on the video page and submit it."""
    app = AppTest.from_file(str(settings.STREAMLIT_APP), default_timeout=30).run()
    urls = [i for i in app.text_input if i.label == "YouTube Video URL"]
    api_keys = [i for i in app.text_input if i.label == "OpenAI API Key"]
    urls[form].set_value(
        "https://www.youtube.com/watch?v=VIDEO_ID-11&list=WL&index=2&t=41s"
    )
    api_keys[form].set_value(api_key)
    return app.button[form].click().run()


@pytest.mark.parametrize("page", ["extraction_methods", "yaml_file", "env_file"])
def test_page_loads(page):
    app = AppTest.from_file(str(settings.STREAMLIT_APP), default_timeout=30).run()
    app.switch_page(f"views/{page}.py").run()

    assert not app.exception
    assert app.title


def test_overview_lists_all_extraction_methods():
    app = AppTest.from_file(str(settings.STREAMLIT_APP), default_timeout=30).run()
    app.switch_page("views/extraction_methods.py").run()

    overview = next(m.value for m in app.markdown if "Overview" in m.value)
    for method in ExtractionMethods:
        assert f"**{format_dropdown_label(method)}**" in overview


@both_forms
def test_successful_result_can_be_downloaded(form, mock_transcript):
    with patch(
        "yt_quick_insights.utils.initialize_llm",
        return_value=FakeListChatModel(responses=["Test Result"]),
    ):
        app = submit_form(form)

    assert not app.exception
    assert not app.error
    markdown = [markdown.value for markdown in app.markdown]
    assert "# [Test Title](https://www.youtube.com/watch?v=VIDEO_ID-11)" in markdown
    assert "Test Result" in markdown
    assert len(app.get("download_button")) == 1


@both_forms
@pytest.mark.parametrize(
    "error_type, status_code, message",
    [
        (AuthenticationError, 401, "Invalid API key provided"),
        (NotFoundError, 404, "Invalid OpenAI model name provided"),
    ],
)
def test_openai_errors_show_error(
    form, error_type, status_code, message, mock_transcript
):
    request = httpx.Request("POST", "https://api.openai.com")
    response = httpx.Response(status_code, request=request)
    error = error_type("Test Error", response=response, body=None)

    with patch(
        "yt_quick_insights.utils.initialize_llm",
        return_value=FailingChatModel(error=error),
    ):
        app = submit_form(form)

    assert not app.exception
    assert message in app.error[0].value


@both_forms
def test_missing_transcript_shows_error(form):
    with patch("yt_quick_insights.youtube_transcript.YoutubeLoader") as mock_loader:
        mock_loader.from_youtube_url.return_value.load.return_value = []
        app = submit_form(form)

    assert not app.exception
    assert "does not have a transcript" in app.error[0].value


@both_forms
def test_invalid_url_shows_error(form):
    with patch("yt_quick_insights.youtube_transcript.YoutubeLoader") as mock_loader:
        mock_loader.from_youtube_url.side_effect = ValueError
        app = submit_form(form)

    assert not app.exception
    assert "Please provide a valid YouTube URL" in app.error[0].value


@both_forms
def test_missing_api_key_shows_error(form, mock_transcript):
    app = submit_form(form, api_key="")

    assert not app.exception
    assert "No API key provided" in app.error[0].value
