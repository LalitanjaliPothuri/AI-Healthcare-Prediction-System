from pathlib import Path

import streamlit as st

from healthcare_ai.pages import PAGE_RENDERERS
from healthcare_ai.storage import initialize_database
from healthcare_ai.utils import safe_rerun

APP_DIR = Path(__file__).resolve().parent


def load_css() -> None:
    css_path = APP_DIR / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def build_sidebar() -> str:
    st.sidebar.title("Healthcare AI System")
    st.sidebar.caption("Use the navigation below to move between modules.")
    user = st.session_state.get("auth_user")
    if user:
        st.sidebar.success(f"{user['full_name']} · {user['role']}")
        if st.sidebar.button("Logout"):
            st.session_state.pop("auth_user", None)
            safe_rerun()
    page = st.sidebar.radio("Pages", list(PAGE_RENDERERS.keys()), index=0)
    st.sidebar.markdown("---")
    st.sidebar.info("Left navigation stays visible while the selected module loads.")
    return page


def main() -> None:
    initialize_database()
    st.set_page_config(page_title="AI-Powered Healthcare Prediction & Resource Management System",
                       page_icon="🏥",
                       layout="wide",
                       initial_sidebar_state="expanded")
    load_css()
    page = build_sidebar()
    renderer = PAGE_RENDERERS[page]
    renderer()


if __name__ == "__main__":
    main()
