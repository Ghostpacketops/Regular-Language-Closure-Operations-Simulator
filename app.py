
import streamlit as st

from ui.styles import load_styles
from ui.dashboard import show_dashboard
from ui.automaton_builder import show_automaton_builder
from ui.closure_operations import show_closure_operations
from ui.string_tester import show_string_tester
from ui.natural_language_generator import (
    show_natural_language_generator,
)


# Application configuration
st.set_page_config(
    page_title="AutomataLab",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load application styling
load_styles()


# Sidebar navigation
with st.sidebar:

    st.markdown(
        """
        <div style="padding:10px 0 20px 0;">
            <div style="
                font-size:25px;
                font-weight:750;
                color:#7DD3FC;
            ">
                ⚙ AutomataLab
            </div>
            <div style="
                color:#94A3B8;
                font-size:12px;
                margin-top:4px;
            ">
                REGULAR LANGUAGE SIMULATOR
            </div>
        </div>
        """.strip(),
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Automaton Builder",
            "Natural Language Generator",
            "Closure Operations",
            "String Tester"
        ],
        index=0,
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("PROJECT INFORMATION")
    st.markdown("**Version:** 1.0")
    st.markdown("**Environment:** Local")
    st.markdown("**Framework:** Streamlit")


# Main page routing
if selected_page == "Dashboard":

    show_dashboard()

elif selected_page == "Automaton Builder":

    show_automaton_builder()

elif selected_page == "Natural Language Generator":

    show_natural_language_generator()

elif selected_page == "Closure Operations":

    show_closure_operations()

elif selected_page == "String Tester":

    show_string_tester()
