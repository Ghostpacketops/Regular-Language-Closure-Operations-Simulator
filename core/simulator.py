
from core.automaton import Automaton
from core.dfa import simulate_dfa
from core.nfa import simulate_nfa


def sort_states(states):
    """Sort states safely, including frozenset states."""
    return sorted(states, key=repr)


def simulate_automaton(
    automaton: Automaton,
    input_string: str
) -> dict:
    """
    Unified DFA/NFA simulator with a detailed execution trace.
    """

    if automaton.automaton_type == "DFA":
        result = simulate_dfa(automaton, input_string)

    elif automaton.automaton_type == "NFA":
        result = simulate_nfa(automaton, input_string)

    else:
        raise ValueError("Unsupported automaton type")

    detailed_trace = []

    if automaton.automaton_type == "DFA":

        for item in result["trace"]:

            step = item["step"]
            symbol = item["symbol"]
            current = item["current_state"]
            next_state = item["next_state"]

            before = [current]

            after = (
                [next_state]
                if next_state is not None
                else []
            )

            detailed_trace.append({
                "step": step,
                "symbol": symbol,
                "state_before": before,
                "state_after": after,
                "remaining_input": (
                    input_string[step:]
                    if step > 0 else input_string
                ),
                "status": item["status"]
            })

        final_states = (
            [result["final_state"]]
            if result["final_state"] is not None
            else []
        )

    else:

        previous_states = []

        for item in result["trace"]:

            step = item["step"]
            current_states = item["active_states"]

            detailed_trace.append({
                "step": step,
                "symbol": item["symbol"],
                "state_before": previous_states,
                "state_after": current_states,
                "remaining_input": (
                    input_string[step:]
                    if step > 0 else input_string
                ),
                "status": item["status"]
            })

            previous_states = current_states

        final_states = result["final_states"]

    return {
        "automaton_name": automaton.name,
        "automaton_type": automaton.automaton_type,
        "input_string": input_string,
        "accepted": result["accepted"],
        "final_states": final_states,
        "trace": detailed_trace,
        "total_steps": len(detailed_trace) - 1,
        "input_length": len(input_string)
    }
