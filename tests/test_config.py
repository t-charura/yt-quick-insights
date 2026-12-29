from yt_quick_insights.config import Settings


def test_unknown_env_file_variables_are_ignored(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_MODEL_NAME", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_MODEL_NAME=test-model\nUNKNOWN_VARIABLE=value\n")

    settings = Settings(_env_file=env_file)

    assert settings.OPENAI_MODEL_NAME == "test-model"
