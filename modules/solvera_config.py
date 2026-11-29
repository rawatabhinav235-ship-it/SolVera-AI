
import os
import streamlit as st

def get_secret(name):
    """Read Render environment or Streamlit secrets."""

    value = os.environ.get(name)

    if value:
        return value

    try:
        value = st.secrets.get(name)

        if value:
            return str(value)

    except (FileNotFoundError, KeyError):
        pass

    raise RuntimeError(
        f"Missing required configuration: {name}"
    )
