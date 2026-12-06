"""Main Streamlit dashboard application.

This module initializes the Streamlit dashboard and loads the
interactive financial analysis pages.
"""

import streamlit as st

st.set_page_config(
    page_title="Nifty 100 Analytics", layout="wide", initial_sidebar_state="expanded"
)

st.title("📈 Nifty 100 Analytics")

# st.sidebar.title("Navigation")

# st.sidebar.success("Dashboard Loaded Successfully!")

st.write(
    """
    ## Welcome

    This is the Nifty100 Analytics Dashboard.

    Use the sidebar to navigate through different pages.
    """
)
