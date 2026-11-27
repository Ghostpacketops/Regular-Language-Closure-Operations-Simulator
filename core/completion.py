
from core.automaton import Automaton


def complete_dfa(dfa: Automaton) -> Automaton:

    if dfa.automaton_type != "DFA":
        raise ValueError("DFA completion requires a DFA")

    states = set(dfa.states)
    transitions = {
        key: set(value)
        for key, value in dfa.transitions.items()
    }

    missing = []

    # Find all missing transitions
    for state in states:
        for symbol in dfa.alphabet:

            destinations = transitions.get(
                (state, symbol), set()
            )

            if not destinations:
                missing.append((state, symbol))

    # No missing transitions: return a complete copy
    if not missing:
        return Automaton(
            name=f"{dfa.name} - Complete",
            automaton_type="DFA",
            states=states,
            alphabet=set(dfa.alphabet),
            transitions=transitions,
            initial_state=dfa.initial_state,
            final_states=set(dfa.final_states)
        )

    # Choose a dead state compatible with our state representation
    if all(isinstance(state, frozenset) for state in states):
        dead_state = frozenset()
    else:
        dead_state = "__DEAD__"

        while dead_state in states:
            dead_state += "_"

    states.add(dead_state)

    # Redirect missing transitions to dead state
    for state, symbol in missing:
        transitions[(state, symbol)] = {dead_state}

    # Dead state loops on every alphabet symbol
    for symbol in dfa.alphabet:
        transitions[(dead_state, symbol)] = {dead_state}

    return Automaton(
        name=f"{dfa.name} - Complete",
        automaton_type="DFA",
        states=states,
        alphabet=set(dfa.alphabet),
        transitions=transitions,
        initial_state=dfa.initial_state,
        final_states=set(dfa.final_states)
    )
