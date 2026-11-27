from __future__ import annotations

from typing import Any

def safe_rerun() -> None:
    """Attempt to rerun the Streamlit app in a backwards-compatible way.

    Some Streamlit builds may not expose `st.experimental_rerun`. This helper
    tries that first, and falls back to toggling a session-state flag and
    calling `st.stop()` which forces Streamlit to halt the script and
    refresh on the next user interaction.
    """
    try:
        import streamlit as st
        if hasattr(st, "experimental_rerun"):
            st.experimental_rerun()
            return
        # Fallback: flip a sentinel and stop execution so Streamlit refreshes
        st.session_state["_needs_rerun"] = not st.session_state.get("_needs_rerun", False)
        st.stop()
    except Exception:
        # As a last resort, attempt to stop the script
        try:
            import streamlit as st
            st.stop()
        except Exception:
            return
