import sys
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from yt_quick_insights.cli import app
from yt_quick_insights.config import settings

runner = CliRunner()


@pytest.mark.parametrize("command", ["--help", "env-location", "yaml-location"])
def test_if_cli_command_works(command):
    result = runner.invoke(app, [command])
    assert result.exit_code == 0
    assert result.output


def test_run_starts_streamlit_with_current_interpreter():
    with patch("yt_quick_insights.cli.cli.subprocess.run") as mock_run:
        result = runner.invoke(app, ["run"])

    assert result.exit_code == 0
    command = mock_run.call_args.args[0]
    assert command[:4] == [sys.executable, "-m", "streamlit", "run"]
    assert command[4] == str(settings.STREAMLIT_APP)
