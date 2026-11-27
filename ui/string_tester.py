
import time

import streamlit as st
import pandas as pd

from core.simulator import simulate_automaton
from core.visualization import generate_automaton_dot


def get_step_transitions(automaton, trace_item):
    """
    Find all transitions taken during the selected execution step.

    Supports multiple simultaneous NFA transitions.
    """

    if trace_item is None:
        return set()

    symbol = trace_item["symbol"]

    if symbol == "START":
        return set()

    before_states = set(trace_item["state_before"])
    after_states = set(trace_item["state_after"])

    highlighted_transitions = set()

    for source in before_states:

        destinations = automaton.get_next_states(
            source,
            symbol
        )

        for destination in destinations:

            if destination in after_states:

                highlighted_transitions.add(
                    (source, symbol, destination)
                )

    return highlighted_transitions


@st.fragment(run_every=0.25)
def render_execution(automaton, result):
    """
    Render the execution controls and diagram.

    The fragment refreshes independently every 0.25 seconds.
    Automatic playback advances according to the selected speed.
    """

    trace = result["trace"]

    if not trace:
        st.warning("No execution trace is available.")
        return

    # Initialize playback state
    if "string_test_step" not in st.session_state:
        st.session_state["string_test_step"] = 0

    if "string_test_playing" not in st.session_state:
        st.session_state["string_test_playing"] = False

    if "string_test_last_tick" not in st.session_state:
        st.session_state["string_test_last_tick"] = time.monotonic()

    # -------------------------------------------------
    # PLAYBACK SPEED
    # -------------------------------------------------

    st.subheader("3. Step-by-Step Execution")

    speed_options = {
        "Slow": 1.5,
        "Normal": 0.75,
        "Fast": 0.25
    }

    col1, col2 = st.columns([2, 1])

    with col1:
        selected_speed = st.selectbox(
            "Playback Speed",
            list(speed_options.keys()),
            index=1,
            key="string_test_speed"
        )

    with col2:
        st.markdown("**Playback Status**")

        if st.session_state["string_test_playing"]:
            st.success("Playing")
        else:
            st.info("Paused")

    playback_interval = speed_options[selected_speed]

    # -------------------------------------------------
    # AUTOMATIC PLAYBACK
    # -------------------------------------------------

    if st.session_state["string_test_playing"]:

        now = time.monotonic()

        last_tick = st.session_state["string_test_last_tick"]

        if now - last_tick >= playback_interval:

            current_step = st.session_state["string_test_step"]

            if current_step < len(trace) - 1:

                st.session_state["string_test_step"] = current_step + 1

                st.session_state["string_test_last_tick"] = now

            else:

                st.session_state["string_test_playing"] = False

    # Keep the selected step within valid bounds
    current_step = st.session_state["string_test_step"]

    current_step = max(
        0,
        min(current_step, len(trace) - 1)
    )

    st.session_state["string_test_step"] = current_step

    # -------------------------------------------------
    # PLAYBACK CONTROLS
    # -------------------------------------------------

    st.markdown("#### Execution Controls")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:

        if st.button(
            "Previous",
            disabled=current_step == 0,
            use_container_width=True
        ):

            st.session_state["string_test_playing"] = False

            st.session_state["string_test_step"] = (
                current_step - 1
            )

            st.session_state["string_test_last_tick"] = time.monotonic()

            st.rerun(scope="fragment")

    with col2:

        if st.button(
            "Play",
            type="primary",
            disabled=st.session_state["string_test_playing"],
            use_container_width=True
        ):

            if current_step >= len(trace) - 1:
                st.session_state["string_test_step"] = 0

            st.session_state["string_test_playing"] = True

            st.session_state["string_test_last_tick"] = time.monotonic()

            st.rerun(scope="fragment")

    with col3:

        if st.button(
            "Pause",
            disabled=not st.session_state["string_test_playing"],
            use_container_width=True
        ):

            st.session_state["string_test_playing"] = False

            st.rerun(scope="fragment")

    with col4:

        if st.button(
            "Next",
            disabled=current_step >= len(trace) - 1,
            use_container_width=True
        ):

            st.session_state["string_test_playing"] = False

            st.session_state["string_test_step"] = (
                current_step + 1
            )

            st.session_state["string_test_last_tick"] = time.monotonic()

            st.rerun(scope="fragment")

    with col5:

        if st.button(
            "Reset",
            use_container_width=True
        ):

            st.session_state["string_test_playing"] = False

            st.session_state["string_test_step"] = 0

            st.session_state["string_test_last_tick"] = time.monotonic()

            st.rerun(scope="fragment")

    # -------------------------------------------------
    # CURRENT EXECUTION STEP
    # -------------------------------------------------

    current_step = st.session_state["string_test_step"]

    current_trace = trace[current_step]

    st.progress(
        (current_step + 1) / len(trace),
        text=f"Step {current_step + 1} of {len(trace)}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Current Step",
        current_step
    )

    col2.metric(
        "Input Symbol",
        current_trace["symbol"]
    )

    col3.metric(
        "Remaining Input",
        current_trace["remaining_input"] or "ε"
    )

    # -------------------------------------------------
    # CURRENT STATE INFORMATION
    # -------------------------------------------------

    st.markdown("#### Current Execution State")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**States Before Transition**")

        before_states = current_trace["state_before"]

        st.write(
            ", ".join(map(str, before_states))
            if before_states else "No active states"
        )

    with col2:

        st.markdown("**States After Transition**")

        after_states = current_trace["state_after"]

        st.write(
            ", ".join(map(str, after_states))
            if after_states else "No active states"
        )

    st.markdown("**Step Status**")

    st.info(current_trace["status"])

    # -------------------------------------------------
    # LIVE AUTOMATON DIAGRAM
    # -------------------------------------------------

    st.divider()

    st.subheader("4. Live Automaton Diagram")

    highlighted_transitions = get_step_transitions(
        automaton,
        current_trace
    )

    dot_source = generate_automaton_dot(
        automaton,
        active_states=after_states,
        highlighted_transitions=highlighted_transitions
    )

    st.graphviz_chart(
        dot_source,
        use_container_width=True
    )

    st.caption(
        f"{len(highlighted_transitions)} transition(s) "
        "highlighted for this execution step."
    )

    # -------------------------------------------------
    # COMPLETE EXECUTION TRACE
    # -------------------------------------------------

    st.divider()

    st.subheader("5. Complete Execution Trace")

    trace_rows = []

    for item in trace:

        trace_rows.append({
            "Step": item["step"],
            "Input Symbol": item["symbol"],
            "Before": (
                ", ".join(map(str, item["state_before"]))
                or "∅"
            ),
            "After": (
                ", ".join(map(str, item["state_after"]))
                or "∅"
            ),
            "Remaining Input": item["remaining_input"] or "ε",
            "Status": item["status"]
        })

    trace_dataframe = pd.DataFrame(trace_rows)

    st.dataframe(
        trace_dataframe,
        use_container_width=True,
        hide_index=True
    )

    # -------------------------------------------------
    # FINAL RESULT
    # -------------------------------------------------

    if current_step == len(trace) - 1:

        if result["accepted"]:
            st.success("Execution completed. The input is ACCEPTED.")
        else:
            st.error("Execution completed. The input is REJECTED.")


def show_string_tester():

    st.caption("AUTOMATALAB / WORKSPACE / STRING TESTER")

    st.title("String Tester")

    st.write(
        "Test input strings against your DFA or NFA "
        "and explore their execution step by step."
    )

    automaton = st.session_state.get("current_automaton")

    if automaton is None:

        st.warning(
            "No automaton found. Create an automaton "
            "in the Automaton Builder first."
        )

        return

    # -------------------------------------------------
    # AUTOMATON INFORMATION
    # -------------------------------------------------

    st.subheader("Selected Automaton")

    col1, col2, col3 = st.columns(3)

    col1.metric("Name", automaton.name)

    col2.metric("Type", automaton.automaton_type)

    col3.metric("States", len(automaton.states))

    st.caption(
        "Alphabet: "
        + ", ".join(sorted(automaton.alphabet))
    )

    st.divider()

    # -------------------------------------------------
    # INPUT STRING
    # -------------------------------------------------

    st.subheader("1. Enter Input String")

    input_string = st.text_input(
        "Input String",
        placeholder="Example: 0101",
        key="string_tester_input"
    )

    st.caption(
        "Enter a string using only the symbols in the automaton alphabet. "
        "Leave it empty to test the empty string."
    )

    if st.button(
        "Run Simulation",
        type="primary",
        use_container_width=True
    ):

        try:

            result = simulate_automaton(
                automaton,
                input_string
            )

            st.session_state["string_test_result"] = result

            st.session_state["string_test_step"] = 0

            st.session_state["string_test_playing"] = False

            st.session_state["string_test_last_tick"] = time.monotonic()

            st.session_state["string_test_error"] = None

        except ValueError as error:

            st.session_state.pop("string_test_result", None)

            st.session_state["string_test_step"] = 0

            st.session_state["string_test_playing"] = False

            st.session_state["string_test_error"] = str(error)

    if st.session_state.get("string_test_error"):

        st.error(
            st.session_state["string_test_error"]
        )

    result = st.session_state.get("string_test_result")

    if result is None:

        st.info(
            "Enter a string and click Run Simulation to begin."
        )

        return

    # -------------------------------------------------
    # SIMULATION RESULT
    # -------------------------------------------------

    st.divider()

    st.subheader("2. Simulation Result")

    if result["accepted"]:

        st.success(
            f"ACCEPTED — The string '{result['input_string']}' "
            "belongs to the language."
        )

    else:

        st.error(
            f"REJECTED — The string '{result['input_string']}' "
            "does not belong to the language."
        )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Input Length",
        result["input_length"]
    )

    col2.metric(
        "Execution Steps",
        result["total_steps"]
    )

    col3.metric(
        "Result",
        "Accepted" if result["accepted"] else "Rejected"
    )

    # -------------------------------------------------
    # EXECUTION PLAYER
    # -------------------------------------------------

    st.divider()

    render_execution(
        automaton,
        result
    )
