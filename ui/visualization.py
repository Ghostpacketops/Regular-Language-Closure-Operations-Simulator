
import streamlit as st

from core.visualization import generate_automaton_dot


def show_visualization():
    st.caption("AUTOMATALAB / WORKSPACE / VISUALIZATION")
    st.title("Automaton Visualization")
    st.write(
        "Explore your DFA and NFA as interactive state-transition diagrams."
    )

    automaton = st.session_state.get("current_automaton")

    if automaton is None:
        st.warning(
            "No automaton found. Please create an automaton "
            "in the Automaton Builder first."
        )
        st.info(
            "Once an automaton is created, its graphical diagram "
            "will appear here."
        )
        return

    # Automaton information
    st.subheader(automaton.name)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Type", automaton.automaton_type)
    col2.metric("States", len(automaton.states))
    col3.metric("Alphabet", len(automaton.alphabet))
    col4.metric(
        "Transitions",
        sum(len(destinations) for destinations in automaton.transitions.values())
    )

    st.divider()

    # State and transition highlighting controls
    st.subheader("Diagram Controls")

    state_options = sorted(automaton.states, key=repr)

    active_states = st.multiselect(
        "Highlight active states",
        options=state_options,
        default=[automaton.initial_state],
        help="Selected states will be highlighted in the diagram."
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
            f"{source} --{symbol}--> {destination}"
        )

    selected_transition_label = st.selectbox(
        "Highlight a transition",
        transition_labels,
        help="Choose a transition to highlight its arrow."
    )

    highlighted_transition = None

    if selected_transition_label != "None":
        selected_index = transition_labels.index(
            selected_transition_label
        ) - 1

        highlighted_transition = transition_options[selected_index]

    st.divider()

    # Generate the diagram
    st.subheader("State Transition Diagram")

    dot_source = generate_automaton_dot(
        automaton,
        active_states=active_states,
        highlighted_transition=highlighted_transition
    )

    if not automaton.transitions:
        st.warning(
            "This automaton has no transitions. "
            "Add transitions in the Automaton Builder to see its full diagram."
        )

    try:
        st.graphviz_chart(
            dot_source,
            use_container_width=True
        )
    except Exception as error:
        st.error(f"Could not render the automaton diagram: {error}")
        st.info(
            "Check that the Graphviz dependency is installed correctly."
        )

    with st.expander("View Graphviz DOT source"):
        st.code(dot_source, language="dot")

    # Automaton details
    st.divider()
    st.subheader("Automaton Details")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Initial State**")
        st.code(str(automaton.initial_state))

        st.markdown("**Final States**")
        st.write(", ".join(sorted(automaton.final_states)) or "None")

    with col2:
        st.markdown("**Alphabet**")
        st.write(", ".join(sorted(automaton.alphabet)) or "Empty")

        st.markdown("**All States**")
        st.write(", ".join(sorted(automaton.states)))


