import re
from typing import Tuple

import requests
from langchain_community.document_loaders import YoutubeLoader
from langchain_core.documents import Document
from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    RequestBlocked,
    VideoUnavailable,
)

OEMBED_URL = "https://www.youtube.com/oembed"
FALLBACK_TITLE = "YouTube Video Title could not be retrieved"


class TranscriptError(Exception):
    """Raised when a transcript can't be retrieved. The message is shown to the user."""


class YoutubeTranscript:
    """
    This class provides functionality to retrieve the transcript and title
    of a YouTube video given its URL, and clean the text for further processing.
    """

    def download_from_url(
        self, video_url: str, video_language: str | list[str]
    ) -> Tuple[str, str]:
        """
        Download the transcript and title of a YouTube video, based on the URL.

        Args:
            video_url: The URL of the YouTube video. Example: "https://www.youtube.com/watch?v=VIDEO_ID"
            video_language: The language of the transcript. Example: "en" or ["en", "de"]

        Returns:
            The title and transcript of the YouTube video.

        Raises:
            ValueError: If the URL is not valid.
            TranscriptError: If the transcript could not be retrieved.
        """
        try:
            # Try loading the transcript from the YouTube URL - not all videos have transcripts
            yt_document = self._load(
                video_url=video_url,
                video_language=video_language,
            )
        except ValueError:
            raise ValueError(
                "Please provide a valid YouTube URL "
                'in the form of "https://www.youtube.com/watch?v=VIDEO_ID".'
            )
        except (IndexError, NoTranscriptFound):
            # YoutubeLoader returns an empty list if transcripts are disabled
            raise TranscriptError(
                "Video does not have a transcript in a supported language. Please try another video."
            )
        except VideoUnavailable:
            raise TranscriptError(
                "This video is not available. Please check the URL or try another video."
            )
        except RequestBlocked:
            raise TranscriptError(
                "YouTube blocked the transcript download. If you are using a VPN, turn it off and try again."
            )
        except CouldNotRetrieveTranscript:
            raise TranscriptError(
                "The transcript of this video could not be retrieved. Please try another video."
            )

        return (
            self._clean_text(self._get_title(yt_document.metadata["source"])),
            self._clean_text(yt_document.page_content),
        )

    @staticmethod
    def get_video_link(video_url: str) -> str:
        """
        Get a clean link to the video, without extras such as playlist or timestamp.

        Args:
            video_url: The URL of the YouTube video in any supported form.

        Returns:
            The link to the video. Example: "https://www.youtube.com/watch?v=VIDEO_ID"
        """
        return f"https://www.youtube.com/watch?v={YoutubeLoader.extract_video_id(video_url)}"

    @staticmethod
    def _get_title(video_id: str) -> str:
        """
        Get the video title from YouTube's oEmbed endpoint, which doesn't need an API key.

        Args:
            video_id: The ID of the YouTube video.

        Returns:
            The video title, or a placeholder if it could not be retrieved.
        """
        try:
            response = requests.get(
                OEMBED_URL,
                params={
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "format": "json",
                },
                timeout=10,
            )
            response.raise_for_status()
            return response.json()["title"]
        except (requests.RequestException, KeyError):
            # A missing title should not prevent the user from getting insights
            return FALLBACK_TITLE

    @staticmethod
    def _load(video_url: str, video_language: str | list[str]) -> Document:
        """
        Load the transcript from the YouTube URL.

        Args:
            video_url: The URL of the YouTube video. Example: "https://www.youtube.com/watch?v=VIDEO_ID"
            video_language: The language of the transcript. Example: "en" or ["en", "de"]

        Returns:
            A Document object containing the transcript of the YouTube video and metadata.

        """
        loader = YoutubeLoader.from_youtube_url(
            youtube_url=video_url,
            language=video_language,
        )
        return loader.load()[0]

    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Clean the text of unwanted characters and whitespaces.

        Args:
            text: The text to clean.

        Returns:
            The cleaned text.
        """
        # Remove unwanted characters
        cleaned = re.sub(r"(\xa0|\n|\[Music])", " ", text)
        # Replace multiple whitespaces with single whitespace
        return re.sub(r"\s+", " ", cleaned)
