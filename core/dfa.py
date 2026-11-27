
from core.automaton import Automaton


def simulate_dfa(automaton: Automaton, input_string: str):

    if automaton.automaton_type != "DFA":
        raise ValueError("Expected a DFA")

    current_state = automaton.initial_state
    trace = []

    trace.append({
        "step": 0,
        "symbol": "START",
        "current_state": current_state,
        "next_state": current_state,
        "status": "Initial state"
    })

    for index, symbol in enumerate(input_string, start=1):

        if symbol not in automaton.alphabet:
            raise ValueError(
                f"Invalid input symbol '{symbol}' at position {index}"
            )

        destinations = automaton.get_next_states(
            current_state, symbol
        )

        if not destinations:
            trace.append({
                "step": index,
                "symbol": symbol,
                "current_state": current_state,
                "next_state": None,
                "status": "Dead transition"
            })

            return {
                "accepted": False,
                "final_state": None,
                "trace": trace
            }

        next_state = next(iter(destinations))

        trace.append({
            "step": index,
            "symbol": symbol,
            "current_state": current_state,
            "next_state": next_state,
            "status": "Transition completed"
        })

        current_state = next_state

    accepted = current_state in automaton.final_states

    return {
        "accepted": accepted,
        "final_state": current_state,
        "trace": trace
    }
