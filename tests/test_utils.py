import pytest
import typer
import yaml

from yt_quick_insights import utils
from yt_quick_insights.task import task_manager


@pytest.mark.parametrize(
    "input_title, expected_output",
    [
        ("Simple Title", "simple_title"),
        ("Title with UPPERCASE and 123", "title_with_uppercase_and_123"),
        ("  Title with spaces  ", "title_with_spaces"),
        ("Title with special chars !@#$%^&*()", "title_with_special_chars"),
        ("Über 5 Fragen: Lohnt es sich?", "über_5_fragen_lohnt_es_sich"),
        ("A" * 250, "a" * 200),  # Test truncation
        ("", ""),  # Test empty string
    ],
)
def test_clean_youtube_video_title_basic_functionality(input_title, expected_output):
    assert utils.clean_youtube_video_title(input_title) == expected_output


@pytest.fixture
def mock_yaml_file():
    return """
    key1: value1
    key2: value2
    """


def test_load_yaml_file_success(tmp_path, mock_yaml_file):
    # Create a temporary YAML file
    file_name = "test.yaml"
    file_path = tmp_path / file_name
    file_path.write_text(mock_yaml_file)

    # Test loading the YAML file
    result = utils.load_yaml_file(file_name, tmp_path)
    assert result == {"key1": "value1", "key2": "value2"}


def test_load_yaml_file_not_found(tmp_path):
    # Test with a non-existent file
    with pytest.raises(FileNotFoundError):
        utils.load_yaml_file("non_existent.yaml", tmp_path)


def test_load_yaml_file_invalid_yaml(tmp_path):
    # Create an invalid YAML file
    file_name = "invalid.yaml"
    file_path = tmp_path / file_name
    file_path.write_text("invalid: yaml: content")

    # Test loading an invalid YAML file
    with pytest.raises(yaml.YAMLError):
        utils.load_yaml_file(file_name, tmp_path)


@pytest.mark.parametrize("api_key", [None, ""])
def test_initialize_llm_without_api_key(api_key):
    with pytest.raises(typer.Abort, match="Missing API key"):
        utils.initialize_llm("gpt-6-luna", api_key)


def test_yaml_location_matches_file_read_by_task_manager():
    assert f"/{task_manager.file_name}[" in utils.get_yaml_location().replace("\\", "/")


@pytest.mark.parametrize(
    "model_name, sends_temperature",
    [("gpt-4.1-mini", True), ("gpt-5.4-mini", False), ("gpt-6-luna", False)],
)
def test_temperature_is_only_sent_to_gpt_4_models(model_name, sends_temperature):
    llm = utils.initialize_llm(model_name, "test-key")
    payload = llm._get_request_payload("Test")
    assert ("temperature" in payload) == sends_temperature
