from unittest.mock import patch

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from yt_quick_insights import DeepDive
from yt_quick_insights.quick_insights import NO_ANSWER_MESSAGE


@pytest.mark.parametrize(
    "response, expected",
    [("Answer", "Answer"), ("", NO_ANSWER_MESSAGE), (" \n", NO_ANSWER_MESSAGE)],
)
def test_deep_dive_never_returns_an_empty_answer(response, expected):
    deep_dive = DeepDive("Title", "Transcript", "Question?")

    with patch(
        "yt_quick_insights.utils.initialize_llm",
        return_value=FakeListChatModel(responses=[response]),
    ):
        assert deep_dive.extract("test-model", "test-key") == expected
