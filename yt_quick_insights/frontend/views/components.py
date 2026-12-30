import re

import streamlit as st
from langchain_community.callbacks import OpenAICallbackHandler

from yt_quick_insights import utils
from yt_quick_insights.config import settings
from yt_quick_insights.frontend.caching import VideoResult
from yt_quick_insights.pricing import calculate_cost
from yt_quick_insights.task import ExtractionMethods
from yt_quick_insights.youtube_transcript import FALLBACK_TITLE

# Constants
default_task = ExtractionMethods.general_summary
default_index = list(ExtractionMethods).index(default_task)

# Usage Guide Information
video_url_info = "**YouTube Video URL**: Paste the YouTube video URL in the designated field (required)."
extraction_method_info = (
    "**Extraction Method**: Select an appropriate method based on the video content. When in doubt, "
    "use the `General Summary` method. "
    "For detailed information on available methods, click [here](/extraction_methods)."
)
model_info = (
    "**OpenAI Model**: Choose your preferred model (default: `gpt-6-luna`). "
    "View all available models [here](https://platform.openai.com/docs/models)."
)
hideo_openai_info = (
    "**Hide Cost & Token Usage**: Check this box to hide the information about cost "
    "and token usage per insight."
)


# Functions


def format_dropdown_label(item):
    string = item.value
    return string.replace("_", " ").title()


def user_input_form(playlist: bool = False):

    with st.form("playlist_user_input_form" if playlist else "user_input_form"):

        url_label = "Playlist URL" if playlist else "YouTube Video URL"
        url = st.text_input(url_label)

        if playlist:
            additional_instructions = st.text_area(
                "Additional Instructions (optional)",
            )
        else:
            additional_instructions = ""

        em_label = (
            "Extraction Method used for individual videos"
            if playlist
            else "Extraction Method"
        )
        extraction_method = st.selectbox(
            em_label,
            ExtractionMethods,
            format_func=format_dropdown_label,
            index=default_index,
        )

        col1, col2 = st.columns(2)

        api_key = col2.text_input("OpenAI API Key", type="password")
        model_name = col1.text_input("OpenAI Model", settings.OPENAI_MODEL_NAME)

        submit = col1.form_submit_button("Get Insights")
        hide_openai_info = col2.toggle("Hide Cost & Token Usage", value=False)

        return (
            url,
            additional_instructions,
            extraction_method,
            api_key,
            model_name,
            submit,
            hide_openai_info,
        )


def display_openai_errors(error_message, model_name):
    if "Missing API key" in str(error_message):
        st.error(
            """
            ##### No API key provided!
            - Enter your API key in the "OpenAI API Key" field.
            - Or set a default value in the `.env` file. Learn more [here](/env_file).
            - Generate a new API key at: https://platform.openai.com/account/api-keys.
            """
        )
    elif "Invalid API key" in str(error_message):
        st.error(
            """
            ##### Invalid API key provided!
            - Make sure your API key is valid.
            - Generate a new API key at: https://platform.openai.com/account/api-keys.
            - Check the "Usage Guide" above to learn how to set your API key correctly.
            """
        )
    elif "Invalid model name" in str(error_message):
        st.error(
            f"""
            ##### Invalid OpenAI model name provided!
            - The model "{model_name}" does not exist or you do not have access to it.
            - You can find all available models at: https://platform.openai.com/docs/models.
            - Learn how to change the default value for OpenAI Model, click [here](/env_file).
            """
        )


def show_cost_and_token_usage(cb: OpenAICallbackHandler, model_name: str):
    col1, col2 = st.columns(2)

    total_cost = calculate_cost(
        model_name=model_name,
        input_tokens=cb.prompt_tokens,
        cached_input_tokens=cb.prompt_tokens_cached,
        output_tokens=cb.completion_tokens,
    )
    if total_cost is None:
        total_cost = cb.total_cost

    # LangChain reports a cost of 0 for models it has no price for
    if cb.total_tokens and not total_cost:
        cost = "- Not available for this model. See [OpenAI pricing](https://developers.openai.com/api/docs/pricing)."
    else:
        cost = f"""- **${total_cost:.4f}**
        - **{total_cost * 100:.2f}¢**"""

    col1.info(
        f"""
        :material/insert_text: Token Usage ({cb.successful_requests} request):
        - Input Tokens: **{cb.prompt_tokens}**
        - Output Tokens: **{cb.completion_tokens}**
        """
    )
    col2.warning(
        f"""
        :material/credit_card: Cost for this summary:
        {cost}
        """
    )


def display_video_result(result: VideoResult, unique_key: str):
    """Show the result below the linked video title and offer it as a download."""
    title = "YouTube Video" if result.title == FALLBACK_TITLE else result.title
    # Titles are plain text, so characters with a meaning in Markdown must be escaped
    escaped_title = re.sub(r"([\\`*_\[\]<>$#~|:])", r"\\\1", title)

    result_container = st.container(border=True)
    result_container.markdown(f"# [{escaped_title}]({result.link})")
    result_container.markdown(result.text)

    download_summary_btn(
        f"# {title}\n\n{result.link}\n\n{result.text}",
        unique_key=unique_key,
        file_name=utils.clean_youtube_video_title(title),
    )


def download_summary_btn(summary: str, unique_key: str, file_name: str = ""):
    col1, col2 = st.columns(2)

    file_format = col2.radio("File format", (".txt", ".md"), key=f"radio_{unique_key}")

    col1.download_button(
        label="DOWNLOAD",
        data=summary,
        file_name=f"{file_name or 'youtube_insights'}{file_format}",
        mime="text/plain",
        key=f"btn_{unique_key}",
    )


def load_css(file_path):
    with open(file_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
