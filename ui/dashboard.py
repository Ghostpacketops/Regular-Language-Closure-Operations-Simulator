
import streamlit as st
from textwrap import dedent


def show_dashboard():

    st.caption("AUTOMATALAB / WORKSPACE")
    st.title("Dashboard")

    # Hero section
    st.markdown(
        dedent("""
        <div class="hero">
            <div class="hero-title">AutomataLab</div>
            <div class="hero-description">
                An interactive simulator for exploring regular languages,
                finite automata and closure operations. Construct automata,
                perform mathematical operations and visualize string
                processing step by step.
            </div>
        </div>
        """),
        unsafe_allow_html=True
    )

    # Project overview
    st.subheader("Project Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Closure Operations", "04")

    with col2:
        st.metric("Automata Models", "02")

    with col3:
        st.metric("Backend Tests", "83")

    with col4:
        st.metric("Development", "In Progress")

    st.caption(
        "Backend test count reflects the 83 passing tests "
        "verified during development."
    )

    st.divider()

    # Closure operations
    st.subheader("Regular Language Operations")

    st.markdown(
        '<p class="muted-text">'
        'Explore the four fundamental closure properties '
        'of regular languages.'
        '</p>',
        unsafe_allow_html=True
    )

    operations = [
        {
            "name": "Union",
            "formula": "A ∪ B",
            "description": "Accept strings belonging to either language."
        },
        {
            "name": "Intersection",
            "formula": "A ∩ B",
            "description": "Accept strings belonging to both languages."
        },
        {
            "name": "Complement",
            "formula": "Ā",
            "description": "Accept strings not belonging to the original language."
        },
        {
            "name": "Difference",
            "formula": "A − B",
            "description": "Accept strings in A but not in B."
        }
    ]

    col1, col2 = st.columns(2)

    for index, operation in enumerate(operations):

        target = col1 if index % 2 == 0 else col2

        with target:

            with st.container(border=True):

                st.markdown(f"**{operation['name']}**")

                st.markdown(
                    f'<div class="operation-formula">'
                    f'{operation["formula"]}'
                    f'</div>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f'<div class="muted-text">'
                    f'{operation["description"]}'
                    f'</div>',
                    unsafe_allow_html=True
                )

    st.divider()

    # Supported automata
    st.subheader("Supported Automata")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Deterministic Finite Automaton (DFA)**")
        st.write(
            "Processes one state at a time with exactly one "
            "transition for each input symbol."
        )

    with col2:
        st.markdown("**Nondeterministic Finite Automaton (NFA)**")
        st.write(
            "Supports multiple active states and epsilon transitions."
        )

    st.divider()

    # Development status
    st.subheader("Development Status")

    st.success(
        "Core automata algorithms implemented and tested."
    )

    st.info(
        "The interactive builder, closure-operation interface "
        "and visualization controls are under development."
    )

    st.markdown(
        '<div class="app-footer">'
        'AUTOMATALAB · REGULAR LANGUAGE SIMULATOR · PYTHON + STREAMLIT'
        '</div>',
        unsafe_allow_html=True
    )
