import os
import tempfile

import pytest
import streamlit as st

# The app reads ~/.insights and the environment when it is imported. Use an empty home directory, so that
# the tests don't depend on the developer's own settings and never use a real API key.
_home = tempfile.TemporaryDirectory()
os.environ["HOME"] = os.environ["USERPROFILE"] = _home.name
os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("OPENAI_MODEL_NAME", None)


@pytest.fixture(autouse=True)
def clear_streamlit_cache():
    """Prevent a test from getting the cached result of another test."""
    st.cache_data.clear()
