
from core.automaton import Automaton
from core.epsilon_closure import epsilon_closure


def simulate_nfa(automaton: Automaton, input_string: str):

    if automaton.automaton_type != "NFA":
        raise ValueError("Expected an NFA")

    current_states = epsilon_closure(
        automaton,
        {automaton.initial_state}
    )

    trace = [{
        "step": 0,
        "symbol": "START",
        "active_states": sorted(current_states),
        "status": "Initial epsilon closure"
    }]

    for index, symbol in enumerate(input_string, start=1):

        if symbol not in automaton.alphabet:
            raise ValueError(
                f"Invalid input symbol '{symbol}' at position {index}"
            )

        next_states = set()

        for state in current_states:
            next_states.update(
                automaton.get_next_states(state, symbol)
            )

        current_states = epsilon_closure(
            automaton,
            next_states
        )

        trace.append({
            "step": index,
            "symbol": symbol,
            "active_states": sorted(current_states),
            "status": "Transition completed"
        })

    accepted = bool(current_states & automaton.final_states)

    return {
        "accepted": accepted,
        "final_states": sorted(current_states),
        "trace": trace
    }
