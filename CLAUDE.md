# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

YouTube Quick Insights is a Python package (published on PyPI as `yt-quick-insights`) that downloads YouTube transcripts
and summarizes them with OpenAI models through LangChain. `insights run` starts a local Streamlit app.

## Commands

The project uses [uv](https://docs.astral.sh/uv/). Supported Python versions: 3.11 to 3.13.

```bash
uv sync                                   # create .venv and install the app with dev dependencies
uv run insights run                       # start the app on http://localhost:8501
uv run insights --help                    # list all CLI commands
uv run pytest                             # run all tests
uv run pytest tests/test_utils.py         # run one test file
uv run pytest -k merge_tasks              # run tests matching a name
uv run black .                            # format
uv run flake8 yt_quick_insights tests     # lint (settings in tox.ini)
uv add <package>                          # add a dependency (updates pyproject.toml and uv.lock)
uv build                                  # build wheel and sdist into dist/
```

Commit `uv.lock` together with dependency changes: CI runs `uv sync --locked` and fails if it is out of date.

## Architecture

Request flow for a single video:

1. `frontend/views/video_insights.py` collects the URL, extraction method, model and API key.
2. `frontend/caching.py` wraps the core calls in `st.cache_data`, so identical requests don't call OpenAI again.
3. `quick_insight_helper.get_quick_insights()` downloads the transcript (`youtube_transcript.py`) and looks up the
   extraction method.
4. `quick_insights.QuickInsights` fills the prompt template and calls the model from `utils.initialize_llm()`.

The other two features follow the same pattern:

- **Deep Dive** (`frontend/views/deep_dive.py`, `quick_insights.DeepDive`): answers a question about one video. It is a tab
  on the video page, not a page of its own.
- **Playlist** (`frontend/views/playlist_insights.py`, `youtube_playlist.PlaylistInsights`): summarizes each video in
  sequence, then merges the summaries with one more model call. This class also draws Streamlit progress elements, so it
  is not independent of the UI.

Pages are registered in `frontend/streamlit_app.py`. Streamlit derives their URLs from the file names, and the help texts
link to them (`/env_file`, `/yaml_file`, `/extraction_methods`), so renaming a page file breaks those links.

### Prompts and extraction methods

- Prompts are YAML files in `yt_quick_insights/data/`. They are LangChain `PromptTemplate`s, so literal braces must be
  escaped as `{{ }}`.
- `task.py` merges `data/extraction_methods.yml` with the user's `~/.insights/extraction_methods.yml` (the user's entries
  win) and builds the `ExtractionMethods` enum **at import time**. Changes need an app restart.
- `frontend/views/components.py` uses `ExtractionMethods.general_summary` as the default, so that key must exist.
- When adding a built-in method, also add it to the overview in `frontend/views/extraction_methods.py`.

### Configuration

`config.py` holds a single `settings` object (pydantic-settings), read from environment variables and `~/.insights/.env`.
The main settings are `OPENAI_API_KEY` and `OPENAI_MODEL_NAME`.

The default model is set in `config.py`, but its name is also written out in `README.md`,
`frontend/views/components.py` and `frontend/views/env_file.py`. Update all of them together.

The displayed cost comes from the price table in `pricing.py`. Models missing there fall back to LangChain's own prices,
which don't cover newer models. When changing the default model, make sure it has an entry.

`utils.initialize_llm()` sets `temperature=0` only for `gpt-4*` models, because newer reasoning models may reject it.

### Error handling

The core classes turn OpenAI errors into `typer.Abort("Invalid API key")` or `typer.Abort("Invalid model name")`, and
`utils.initialize_llm()` raises `typer.Abort("Missing API key")`.
`components.display_openai_errors()` matches on those exact strings, so keep both sides in sync.

`YoutubeTranscript` turns transcript failures into `TranscriptError`. The video and Deep Dive views show its message to
the user as is.

## Conventions

- Google-style docstrings and type hints; black formatting; 120 character line limit in flake8.
- Tests must not need network access or an API key. Mock `YoutubeLoader`, `requests.get` and `utils.load_yaml_file`, as
  the existing tests do.
- `tests/conftest.py` points the home directory to an empty folder, so tests never read the developer's `~/.insights`.
- The CLI starts Streamlit with `sys.executable -m streamlit`, not `streamlit`, because isolated installs such as
  `uv tool install` don't put it on PATH.
- Commit messages must not mention Claude: no `Co-Authored-By: Claude` line or similar.

## Dependency notes

- `youtube-transcript-api` is pinned to an exact version. YouTube changes have broken transcript downloads before, so test
  with a real video when updating it.
- `typer` must stay at 0.15.4 or later: earlier 0.15 versions allow a `click` version that crashes `insights --help`.
- Video titles come from YouTube's oEmbed endpoint, with a placeholder title as fallback. `pytube` is only used to read
  playlists.
