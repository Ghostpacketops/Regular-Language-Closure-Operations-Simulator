
import streamlit as st
import pandas as pd

from core.automaton import Automaton, EPSILON
from core.visualization import generate_automaton_dot
from core.automaton_storage import (
    save_automaton,
    load_automaton_library,
    delete_automaton,
)


def format_state(state):
    """Format ordinary and composite automaton states."""

    if isinstance(state, frozenset):
        if not state:
            return "∅"

        items = sorted(
            (format_state(item) for item in state)
        )
        return "{" + ", ".join(items) + "}"

    if isinstance(state, tuple):
        items = [
            format_state(item)
            for item in state
        ]
        return "(" + ", ".join(items) + ")"

    return str(state)


def parse_items(value):
    """Convert comma-separated values into a set."""

    return {
        item.strip()
        for item in value.split(",")
        if item.strip()
    }


def parse_transitions(value, automaton_type):
    """Parse transition definitions."""

    transitions = {}

    for line_number, line in enumerate(value.splitlines(), start=1):

        line = line.strip()

        if not line:
            continue

        parts = line.split(",", 2)

        if len(parts) != 3:
            raise ValueError(
                f"Line {line_number}: Use source,symbol,destination format."
            )

        source, symbol, destination_text = [
            part.strip() for part in parts
        ]

        if not source or not symbol or not destination_text:
            raise ValueError(
                f"Line {line_number}: All transition fields are required."
            )

        if "|" in source or "|" in symbol:
            raise ValueError(
                f"Line {line_number}: Invalid source or symbol."
            )

        key = (source, symbol)

        if key in transitions:
            raise ValueError(
                f"Line {line_number}: Duplicate transition for "
                f"{source} on {symbol}."
            )

        destinations = {
            destination.strip()
            for destination in destination_text.split("|")
            if destination.strip()
        }

        if not destinations:
            raise ValueError(
                f"Line {line_number}: At least one destination is required."
            )

        if automaton_type == "DFA" and len(destinations) != 1:
            raise ValueError(
                f"Line {line_number}: DFA must have exactly one "
                "destination per defined transition."
            )

        transitions[key] = destinations

    return transitions


def build_automaton(
    name,
    automaton_type,
    states_text,
    alphabet_text,
    initial_state,
    final_states_text,
    transitions_text
):
    """Create and validate an Automaton."""

    states = parse_items(states_text)
    alphabet = parse_items(alphabet_text)
    final_states = parse_items(final_states_text)

    transitions = parse_transitions(
        transitions_text,
        automaton_type
    )

    return Automaton(
        name=name.strip() or "Custom Automaton",
        automaton_type=automaton_type,
        states=states,
        alphabet=alphabet,
        transitions=transitions,
        initial_state=initial_state.strip(),
        final_states=final_states
    )


def show_automaton_library():
    """Display saved automata with load and delete controls."""

    st.divider()
    st.subheader("Saved Automaton Library")

    st.caption(
        "Your latest 8 automata are stored locally and remain "
        "available after restarting the application."
    )

    try:
        library = load_automaton_library()

    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        st.error(f"Could not load automaton library: {error}")
        return

    if not library:
        st.info(
            "Your library is empty. Create an automaton "
            "to automatically save it here."
        )
        return

    st.caption(f"{len(library)} of 8 saved automata")

    for index, record in enumerate(library):

        automaton = record["automaton"]
        automaton_id = record["id"]

        with st.container(border=True):

            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:

                st.markdown(f"**{automaton.name}**")

                st.caption(
                    f"{automaton.automaton_type} · "
                    f"{len(automaton.states)} states · "
                    f"{len(automaton.transitions)} transition definitions"
                )

                st.caption(
                    f"Saved: {record['created_at'][:19].replace('T', ' ')}"
                )

            with col2:

                if st.button(
                    "Load",
                    key=f"load_automaton_{automaton_id}",
                    type="primary",
                    use_container_width=True
                ):

                    st.session_state["current_automaton"] = automaton

                    st.session_state[
                        "current_automaton_library_id"
                    ] = automaton_id

                    st.session_state["active_automaton_states"] = [
                        automaton.initial_state
                    ]

                    st.session_state[
                        "highlighted_automaton_transition"
                    ] = "None"

                    # Clear previous string simulation
                    st.session_state.pop("string_test_result", None)
                    st.session_state.pop("string_test_error", None)
                    st.session_state["string_test_step"] = 0
                    st.session_state["string_test_playing"] = False

                    st.success(
                        f"{automaton.name} loaded successfully!"
                    )

                    st.rerun()

            with col3:

                if st.button(
                    "Delete",
                    key=f"delete_automaton_{automaton_id}",
                    use_container_width=True
                ):

                    try:
                        delete_automaton(automaton_id)

                        if st.session_state.get(
                            "current_automaton_library_id"
                        ) == automaton_id:

                            st.session_state.pop(
                                "current_automaton_library_id",
                                None
                            )

                        st.success("Automaton deleted.")
                        st.rerun()

                    except RuntimeError as error:
                        st.error(str(error))


def show_automaton_builder():

    st.caption("AUTOMATALAB / WORKSPACE / BUILDER")
    st.title("Automaton Builder")

    st.write(
        "Create your own deterministic or nondeterministic "
        "finite automaton and visualize it instantly."
    )

    # -------------------------------------------------
    # SAVED AUTOMATON LIBRARY
    # -------------------------------------------------

    show_automaton_library()

    st.divider()

    st.subheader("Create New Automaton")

    with st.form("automaton_builder_form"):

        st.subheader("1. Automaton Configuration")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Automaton Name",
                value="My Automaton"
            )

        with col2:
            automaton_type = st.selectbox(
                "Automaton Type",
                ["DFA", "NFA"]
            )

        st.divider()

        st.subheader("2. States and Alphabet")

        col1, col2 = st.columns(2)

        with col1:

            states_text = st.text_input(
                "States",
                placeholder="q0, q1, q2"
            )

            alphabet_text = st.text_input(
                "Alphabet",
                placeholder="0, 1"
            )

        with col2:

            initial_state = st.text_input(
                "Initial State",
                placeholder="q0"
            )

            final_states_text = st.text_input(
                "Final States",
                placeholder="q2"
            )

        st.caption(
            "Enter states, alphabet symbols and final states "
            "as comma-separated values."
        )

        st.divider()

        st.subheader("3. Transition Definitions")

        st.write(
            "Enter one transition per line using "
            "source,symbol,destination format."
        )

        if automaton_type == "DFA":

            st.code(
                "q0,0,q1\n"
                "q0,1,q0\n"
                "q1,0,q0\n"
                "q1,1,q1",
                language="text"
            )

        else:

            st.code(
                "q0,0,q0|q1\n"
                "q0,1,q0\n"
                "q1,ε,q2",
                language="text"
            )

            st.caption(
                "Use | between multiple destinations. "
                "Use ε for epsilon transitions."
            )

        transitions_text = st.text_area(
            "Transitions",
            height=180,
            placeholder="q0,0,q1\nq0,1,q0"
        )

        submitted = st.form_submit_button(
            "Create Automaton",
            type="primary",
            use_container_width=True
        )

    # -------------------------------------------------
    # CREATE AND AUTOMATICALLY SAVE
    # -------------------------------------------------

    if submitted:

        try:

            automaton = build_automaton(
                name,
                automaton_type,
                states_text,
                alphabet_text,
                initial_state,
                final_states_text,
                transitions_text
            )

            automaton_id = save_automaton(automaton)

            st.session_state["current_automaton"] = automaton

            st.session_state[
                "current_automaton_library_id"
            ] = automaton_id

            st.session_state["active_automaton_states"] = [
                automaton.initial_state
            ]

            st.session_state[
                "highlighted_automaton_transition"
            ] = "None"

            # Clear previous simulation
            st.session_state.pop("string_test_result", None)
            st.session_state.pop("string_test_error", None)
            st.session_state["string_test_step"] = 0
            st.session_state["string_test_playing"] = False

            st.success(
                f"{automaton.name} created, validated and saved successfully!"
            )

            st.rerun()

        except (ValueError, TypeError) as error:

            st.session_state.pop("current_automaton", None)

            st.error(f"Automaton validation failed: {error}")

        except RuntimeError as error:

            st.error(
                f"Automaton was created but could not be saved: {error}"
            )

    # -------------------------------------------------
    # CURRENT AUTOMATON
    # -------------------------------------------------

    automaton = st.session_state.get("current_automaton")

    if automaton is None:
        return

    st.divider()

    st.subheader("4. Generated Automaton")

    col1, col2, col3 = st.columns(3)

    col1.metric("States", len(automaton.states))
    col2.metric("Alphabet", len(automaton.alphabet))

    total_transitions = sum(
        len(destinations)
        for destinations in automaton.transitions.values()
    )

    col3.metric("Transitions", total_transitions)

    st.success("Automaton is valid.")

    # -------------------------------------------------
    # FORMAL SPECIFICATION
    # -------------------------------------------------

    st.markdown("### Formal Specification")

    state_list = sorted(automaton.states, key=repr)
    final_state_list = sorted(automaton.final_states, key=repr)

    transition_specification = []

    for (source, symbol), destinations in sorted(
        automaton.transitions.items(),
        key=lambda item: (
            repr(item[0][0]),
            repr(item[0][1])
        )
    ):

        destination_text = ", ".join(
            format_state(destination)
            for destination in sorted(destinations, key=repr)
        )

        transition_specification.append(
            f"δ({format_state(source)}, {symbol}) = "
            f"{destination_text}"
        )

    specification = (
        f"M = (Q, Σ, δ, q0, F)\n\n"
        f"Q  = {{{', '.join(format_state(s) for s in state_list)}}}\n"
        f"Σ  = {sorted(automaton.alphabet)}\n"
        f"q0 = {format_state(automaton.initial_state)}\n"
        f"F  = {{{', '.join(format_state(s) for s in final_state_list)}}}\n\n"
        f"Transitions:\n"
        + "\n".join(transition_specification)
    )

    st.code(specification, language="text")

    # -------------------------------------------------
    # TRANSITION TABLE
    # -------------------------------------------------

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
                format_state(destination)
                for destination in sorted(destinations, key=repr)
            )
        })

    if rows:

        dataframe = pd.DataFrame(rows)

        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No transitions have been defined.")

    # -------------------------------------------------
    # GRAPHICAL VISUALIZATION
    # -------------------------------------------------

    st.divider()

    st.subheader("5. Automaton State Diagram")

    st.write(
        "This diagram is automatically generated from "
        "your automaton's states and transitions."
    )

    state_options = sorted(automaton.states, key=repr)

    active_states = st.multiselect(
        "Highlight active states",
        options=state_options,
        format_func=format_state,
        key="active_automaton_states"
    )

    transition_options = []

    for (source, symbol), destinations in sorted(
        automaton.transitions.items(),
        key=lambda item: (
            repr(item[0][0]),
            repr(item[0][1])
        )
    ):

        for destination in sorted(destinations, key=repr):

            transition_options.append(
                (source, symbol, destination)
            )

    transition_labels = ["None"]

    for source, symbol, destination in transition_options:

        transition_labels.append(
            f"{format_state(source)} --{symbol}--> "
            f"{format_state(destination)}"
        )

    selected_transition = st.selectbox(
        "Highlight a transition",
        transition_labels,
        key="highlighted_automaton_transition"
    )

    highlighted_transition = None

    if selected_transition != "None":

        selected_index = (
            transition_labels.index(selected_transition) - 1
        )

        highlighted_transition = transition_options[selected_index]

    dot_source = generate_automaton_dot(
        automaton,
        active_states=active_states,
        highlighted_transition=highlighted_transition
    )

    if not automaton.transitions:

        st.warning(
            "This automaton has no transitions. "
            "The diagram currently shows only its states."
        )

    st.graphviz_chart(
        dot_source,
        use_container_width=True
    )

    with st.expander("View Graphviz DOT source"):
        st.code(dot_source, language="dot")

    with st.expander("View Automaton Summary"):
        summary = automaton.summary()

        summary["states"] = [
            format_state(state)
            for state in sorted(automaton.states, key=repr)
        ]

        summary["final_states"] = [
            format_state(state)
            for state in sorted(automaton.final_states, key=repr)
        ]

        st.json(summary)
