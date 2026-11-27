
import streamlit as st
import pandas as pd

from core.natural_language_generator import (
    generate_natural_language_automaton,
)
from core.visualization import generate_automaton_dot
from core.automaton_storage import save_automaton


def show_generated_automaton(automaton):
    """Display the generated DFA."""

    st.divider()
    st.subheader("Generated Automaton")

    col1, col2, col3 = st.columns(3)

    col1.metric("States", len(automaton.states))
    col2.metric("Alphabet", len(automaton.alphabet))

    total_transitions = sum(
        len(destinations)
        for destinations in automaton.transitions.values()
    )

    col3.metric("Transitions", total_transitions)

    st.success("Automaton generated and validated successfully.")

    # Formal specification
    st.markdown("### Formal Specification")

    state_list = sorted(automaton.states, key=repr)
    final_list = sorted(automaton.final_states, key=repr)

    transition_lines = []

    for (source, symbol), destinations in sorted(
        automaton.transitions.items(),
        key=lambda item: (
            repr(item[0][0]),
            repr(item[0][1])
        )
    ):
        destination_text = ", ".join(
            sorted(destinations, key=repr)
        )

        transition_lines.append(
            f"δ({source}, {symbol}) = {destination_text}"
        )

    specification = (
        f"M = (Q, Σ, δ, q0, F)\n\n"
        f"Q  = {state_list}\n"
        f"Σ  = {sorted(automaton.alphabet)}\n"
        f"q0 = {automaton.initial_state}\n"
        f"F  = {final_list}\n\n"
        f"Transitions:\n"
        + "\n".join(transition_lines)
    )

    st.code(specification, language="text")

    # Transition table
    st.markdown("### Transition Table")

    rows = []

    for (source, symbol), destinations in sorted(
        automaton.transitions.items(),
        key=lambda item: (
            repr(item[0][0]),
            repr(item[0][1])
        )
    ):
        rows.append({
            "Current State": source,
            "Input Symbol": symbol,
            "Next State(s)": ", ".join(
                sorted(destinations, key=repr)
            )
        })

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transitions available.")

    # Diagram
    st.divider()
    st.subheader("Automaton State Diagram")

    dot_source = generate_automaton_dot(automaton)

    st.graphviz_chart(
        dot_source,
        use_container_width=True
    )

    with st.expander("View Graphviz DOT source"):
        st.code(dot_source, language="dot")


def show_natural_language_generator():

    st.caption("AUTOMATALAB / WORKSPACE / NATURAL LANGUAGE GENERATOR")
    st.title("Natural Language Generator")

    st.write(
        "Describe a regular language in simple English. "
        "AutomataLab will construct a DFA using its local "
        "rule-based Python engine."
    )

    st.info(
        "This generator uses predefined Python rules. "
        "No AI model, external API or internet connection is required."
    )

    # Prompt examples
    with st.expander("View supported prompt examples"):

        st.markdown(
            """
            **Starting with**
            ```text
            Create a DFA over {0,1} starting with `10`
            ```

            **Ending with**
            ```text
            Create a DFA over {a,b} ending with `ab`
            ```

            **Containing a sequence**
            ```text
            Create a DFA over {0,1} containing `11`
            ```

            **Even number of symbols**
            ```text
            Create a DFA over {0,1} with an even number of zeros
            ```

            **Odd number of symbols**
            ```text
            Create a DFA over {a,b} with an odd number of a
            ```

            **Only one symbol**
            ```text
            Create a DFA over {0,1} containing only 0
            ```

            **Exact length**
            ```text
            Create a DFA over {a,b} of exactly 3 length
            ```

            **Minimum length**
            ```text
            Create a DFA over {0,1} of at least 2 length
            ```
            """
        )

    st.divider()

    st.subheader("1. Describe Your Regular Language")

    with st.form("natural_language_generator_form"):

        prompt = st.text_area(
            "Enter your automaton requirement",
            height=130,
            placeholder=(
                "Create a DFA over {0,1} that accepts "
                "binary strings ending with `01`."
            )
        )

        submitted = st.form_submit_button(
            "Generate Automaton",
            type="primary",
            use_container_width=True
        )

    # Generate automaton
    if submitted:

        try:
            automaton = generate_natural_language_automaton(
                prompt
            )

            st.session_state[
                "natural_language_automaton"
            ] = automaton

            st.session_state[
                "natural_language_saved_id"
            ] = None

            st.session_state[
                "current_automaton"
            ] = automaton

            st.session_state.pop(
                "current_automaton_library_id",
                None
            )

            # Clear previous string simulation
            st.session_state.pop("string_test_result", None)
            st.session_state.pop("string_test_error", None)
            st.session_state["string_test_step"] = 0
            st.session_state["string_test_playing"] = False

            st.success("Automaton generated successfully!")

        except (ValueError, TypeError) as error:

            st.session_state.pop(
                "natural_language_automaton",
                None
            )

            st.session_state.pop(
                "natural_language_saved_id",
                None
            )

            st.error(f"Could not generate automaton: {error}")

    # Display generated automaton
    automaton = st.session_state.get(
        "natural_language_automaton"
    )

    if automaton is None:
        return

    st.divider()
    st.subheader("2. Save Generated Automaton")

    saved_id = st.session_state.get(
        "natural_language_saved_id"
    )

    if saved_id is None:

        if st.button(
            "Save to Automaton Library",
            type="primary",
            use_container_width=True
        ):

            try:
                saved_id = save_automaton(automaton)

                st.session_state[
                    "natural_language_saved_id"
                ] = saved_id

                st.session_state[
                    "current_automaton_library_id"
                ] = saved_id

                st.success(
                    "Automaton saved to your local library!"
                )

                st.rerun()

            except RuntimeError as error:
                st.error(f"Could not save automaton: {error}")

    else:

        st.success(
            "This automaton is already saved in your library."
        )

    # Show automaton details
    show_generated_automaton(automaton)

    st.caption(
        "The generated automaton is also available in "
        "the String Tester during this session."
    )
