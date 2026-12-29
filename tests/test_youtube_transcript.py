from unittest.mock import patch, MagicMock

import pytest
import requests
from youtube_transcript_api import (
    AgeRestricted,
    IpBlocked,
    NoTranscriptFound,
    VideoUnavailable,
)

from yt_quick_insights import YoutubeTranscript
from yt_quick_insights.youtube_transcript import FALLBACK_TITLE, TranscriptError


@pytest.fixture
def youtube_transcript():
    return YoutubeTranscript()


@pytest.fixture
def mock_loader():
    with patch("yt_quick_insights.youtube_transcript.YoutubeLoader") as mock:
        yield mock


@pytest.fixture
def mock_get():
    with patch("yt_quick_insights.youtube_transcript.requests.get") as mock:
        mock.return_value.json.return_value = {"title": "Test Title"}
        yield mock


def test_download_from_url_success(youtube_transcript, mock_loader, mock_get):
    mock_document = MagicMock()
    mock_document.metadata = {"source": "VIDEO_ID"}
    mock_document.page_content = "Test Content"
    mock_loader.from_youtube_url.return_value.load.return_value = [mock_document]

    title, transcript = youtube_transcript.download_from_url(
        "https://www.youtube.com/watch?v=VIDEO_ID", "en"
    )

    assert title == "Test Title"
    assert transcript == "Test Content"
    mock_loader.from_youtube_url.assert_called_once()
    assert mock_get.call_args.kwargs["params"]["url"].endswith("watch?v=VIDEO_ID")


def test_get_title_falls_back_on_request_error(mock_get):
    mock_get.side_effect = requests.ConnectionError
    assert YoutubeTranscript._get_title("VIDEO_ID") == FALLBACK_TITLE


def test_get_title_falls_back_on_http_error(mock_get):
    mock_get.return_value.raise_for_status.side_effect = requests.HTTPError
    assert YoutubeTranscript._get_title("VIDEO_ID") == FALLBACK_TITLE


def test_download_from_url_invalid_url(youtube_transcript, mock_loader):
    mock_loader.from_youtube_url.side_effect = ValueError

    with pytest.raises(ValueError, match="Please provide a valid YouTube URL"):
        youtube_transcript.download_from_url("invalid_url", "en")


@pytest.mark.parametrize(
    "error, message",
    [
        (IndexError(), "does not have a transcript"),
        (NoTranscriptFound("VIDEO_ID", ["en"], []), "does not have a transcript"),
        (VideoUnavailable("VIDEO_ID"), "not available"),
        (IpBlocked("VIDEO_ID"), "VPN"),
        (AgeRestricted("VIDEO_ID"), "could not be retrieved"),
    ],
)
def test_download_from_url_transcript_errors(
    youtube_transcript, mock_loader, error, message
):
    mock_loader.from_youtube_url.return_value.load.side_effect = error

    with pytest.raises(TranscriptError, match=message):
        youtube_transcript.download_from_url(
            "https://www.youtube.com/watch?v=VIDEO_ID", "en"
        )


def test_clean_text():
    text = "Hello\xa0world\n[Music] This is a test"
    cleaned_text = YoutubeTranscript._clean_text(text)
    assert cleaned_text == "Hello world This is a test"
