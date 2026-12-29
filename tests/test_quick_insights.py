from unittest.mock import patch

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from yt_quick_insights import DeepDive, QuickInsights
from yt_quick_insights.quick_insights import NO_ANSWER_MESSAGE


@pytest.mark.parametrize(
    "insights",
    [
        QuickInsights("Test Title", "Transcript with {braces}", "Test Task"),
        DeepDive("Test Title", "Transcript with {braces}", "Test Task"),
    ],
    ids=["quick_insights", "deep_dive"],
)
def test_prompt_sent_to_model_contains_all_inputs(insights):
    prompts = []

    def fake_llm(prompt):
        prompts.append(prompt.to_string())
        return AIMessage("Answer")

    with patch(
        "yt_quick_insights.utils.initialize_llm", return_value=RunnableLambda(fake_llm)
    ):
        assert insights.extract("test-model", "test-key") == "Answer"

    assert len(prompts) == 1
    for text in ("Test Title", "Test Task", "Transcript with {braces}"):
        assert text in prompts[0]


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
