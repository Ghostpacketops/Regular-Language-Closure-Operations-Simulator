
import streamlit as st
import pandas as pd

from core.closure import apply_closure_operation
from core.visualization import generate_automaton_dot
from core.automaton_storage import (
    load_automaton_library,
    save_automaton,
)


def format_state(state):
    """Format individual and composite automaton states."""

    if isinstance(state, frozenset):
        if not state:
            return "∅"

        return "{" + ", ".join(
            sorted((format_state(item) for item in state))
        ) + "}"

    if isinstance(state, tuple):
        return "(" + ", ".join(
            format_state(item) for item in state
        ) + ")"

    return str(state)


def show_result(automaton):
    """Display the generated automaton."""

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

    st.success("Closure operation completed successfully.")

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
            format_state(state)
            for state in sorted(destinations, key=repr)
        )

        transition_lines.append(
            f"δ({format_state(source)}, {symbol}) = {destination_text}"
        )

    specification = (
        f"M = (Q, Σ, δ, q0, F)\n\n"
        f"Q  = {{{', '.join(format_state(s) for s in state_list)}}}\n"
        f"Σ  = {sorted(automaton.alphabet)}\n"
        f"q0 = {format_state(automaton.initial_state)}\n"
        f"F  = {{{', '.join(format_state(s) for s in final_list)}}}\n\n"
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
            "Current State": format_state(source),
            "Input Symbol": symbol,
            "Next State(s)": ", ".join(
                format_state(state)
                for state in sorted(destinations, key=repr)
            )
        })

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transitions are available.")

    # State diagram
    st.divider()
    st.subheader("Automaton State Diagram")

    dot_source = generate_automaton_dot(automaton)

    st.graphviz_chart(
        dot_source,
        use_container_width=True
    )

    with st.expander("View Graphviz DOT source"):
        st.code(dot_source, language="dot")


def show_closure_operations():

    st.caption("AUTOMATALAB / WORKSPACE / CLOSURE OPERATIONS")
    st.title("Closure Operations")

    st.write(
        "Perform regular language closure operations using "
        "automata saved in your local library."
    )

    # Load saved automata
    try:
        library = load_automaton_library()

    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        st.error(f"Could not load automaton library: {error}")
        return

    if not library:
        st.warning(
            "Your automaton library is empty. "
            "Create and save automata in Automaton Builder first."
        )
        return

    automata = {
        record["id"]: record["automaton"]
        for record in library
    }

    def automaton_label(automaton_id):
        automaton = automata[automaton_id]

        return (
            f"{automaton.name} "
            f"({automaton.automaton_type}, "
            f"{len(automaton.states)} states)"
        )

    st.subheader("1. Select Operation")

    with st.form("closure_operations_form"):

        operation = st.selectbox(
            "Closure Operation",
            [
                "Union",
                "Intersection",
                "Difference",
                "Complement"
            ]
        )

        st.divider()

        st.subheader("2. Select Automata")

        automaton_a_id = st.selectbox(
            "Automaton A",
            options=list(automata.keys()),
            format_func=automaton_label
        )

        automaton_b_id = None

        if operation != "Complement":

            automaton_b_id = st.selectbox(
                "Automaton B",
                options=list(automata.keys()),
                format_func=automaton_label
            )

        st.caption(
            "Complement requires one automaton. "
            "Union, Intersection and Difference require two."
        )

        submitted = st.form_submit_button(
            "Generate Result",
            type="primary",
            use_container_width=True
        )

    # Generate result
    if submitted:

        try:
            automaton_a = automata[automaton_a_id]

            automaton_b = (
                automata[automaton_b_id]
                if automaton_b_id is not None
                else None
            )

            result = apply_closure_operation(
                operation.lower(),
                automaton_a,
                automaton_b
            )

            st.session_state["closure_result"] = result
            st.session_state["closure_result_saved_id"] = None

            # Make the result available to String Tester
            st.session_state["current_automaton"] = result
            st.session_state.pop(
                "current_automaton_library_id",
                None
            )

            # Clear previous simulation
            st.session_state.pop("string_test_result", None)
            st.session_state.pop("string_test_error", None)
            st.session_state["string_test_step"] = 0
            st.session_state["string_test_playing"] = False

            st.success(
                f"{operation} generated successfully!"
            )

        except (ValueError, TypeError, KeyError) as error:
            st.error(f"Could not perform operation: {error}")

    # Display previously generated result
    result = st.session_state.get("closure_result")

    if result is None:
        return

    st.divider()
    st.subheader("3. Save Generated Automaton")

    saved_id = st.session_state.get(
        "closure_result_saved_id"
    )

    if saved_id is None:

        if st.button(
            "Save Result to Automaton Library",
            type="primary",
            use_container_width=True
        ):

            try:
                saved_id = save_automaton(result)

                st.session_state[
                    "closure_result_saved_id"
                ] = saved_id

                st.session_state[
                    "current_automaton_library_id"
                ] = saved_id

                st.success(
                    "Generated automaton saved to your library!"
                )

                st.rerun()

            except RuntimeError as error:
                st.error(f"Could not save result: {error}")

    else:
        st.success(
            "This generated automaton is already saved "
            "in your local library."
        )

    # Show generated automaton
    show_result(result)
