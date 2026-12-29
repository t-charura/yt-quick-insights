import re
from pathlib import Path

import typer
import yaml
from langchain_openai import ChatOpenAI
from pydantic import SecretStr
from rich.console import Console
from rich.markdown import Markdown

from yt_quick_insights.config import settings


def clean_youtube_video_title(video_title: str) -> str:
    """
    Remove unwanted characters from the YouTube video title, because the title is used as a filename.

    Args:
        video_title: The title of the YouTube video

    Returns:
        The cleaned video title
    """
    allowed_chars = re.sub(r"[^a-z0-9 ]", "", video_title.lower()).strip()
    return re.sub(r"\s+", " ", allowed_chars).replace(" ", "_")[0:200]


def load_yaml_file(file_name: str, directory: Path) -> dict[str, str]:
    """
    Load a YAML file from either the project directory or the user's home directory

    Args:
        file_name: The name of the YAML file
        directory: The directory where the YAML file is located

    Returns:
        The content of the YAML file as a dictionary

    Raises:
        yaml.YAMLError: If there is an error parsing the YAML file
    """
    yaml_file = directory / file_name

    try:
        with open(yaml_file, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)
    except UnicodeDecodeError:
        raise ValueError(f"Encoding issue in file: {yaml_file}")
    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Error parsing YAML file {yaml_file}: {e}")


def initialize_llm(model_name: str, api_key: str | None) -> ChatOpenAI:
    """
    Return an LLM instance

    Args:
        model_name: The name of the model to use
        api_key: The API key to use

    Returns:
        LLM instance

    Raises:
        typer.Abort: If no API key is provided
    """
    if not api_key:
        raise typer.Abort("Missing API key")

    # Newer models are reasoning models, which may reject a custom temperature
    if model_name.startswith("gpt-4"):
        return ChatOpenAI(
            model=model_name,
            api_key=SecretStr(api_key),
            temperature=0,
        )

    return ChatOpenAI(model=model_name, api_key=SecretStr(api_key))


def save_to_file(file_name: str, content: str) -> None:
    """
    Save the given result to a file with the given file name.

    Args:
        file_name: The name of the file to save to.
        content: The content to save to the file.
    """
    with open(file_name, "w", encoding="utf-8") as file:
        file.write(content)


def get_yaml_location() -> str:
    """
    Returns the location of the yaml file
    """
    return (
        "YouTube Quick Insights is looking for the yaml file at the following location:\n"
        f'--> [green bold]{settings.LOCAL_CONFIG_DIR / "extraction_methods.yml"}[/green bold] <--'
    )


def env_information() -> str:
    """
    Returns the location of the .env file
    """
    return (
        "YouTube Quick Insights is looking for the .env file at the following location:\n"
        f'--> [green bold]{settings.LOCAL_CONFIG_DIR / ".env"}[/green bold] <--'
    )


def show_markdown_output(output: str) -> None:
    """
    Show markdown output in the console.

    Args
        output: The markdown output
    """
    console = Console()
    console.print(Markdown(output))
