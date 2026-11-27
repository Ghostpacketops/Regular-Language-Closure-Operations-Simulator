
from core.automaton import Automaton, EPSILON


def epsilon_closure(
    automaton: Automaton,
    states: set[str]
) -> set[str]:

    if automaton.automaton_type != "NFA":
        raise ValueError("Epsilon closure requires an NFA")

    if not states.issubset(automaton.states):
        raise ValueError("Unknown state in input set")

    closure = set(states)
    stack = list(states)

    while stack:

        current = stack.pop()

        next_states = automaton.get_next_states(
            current, EPSILON
        )

        for state in next_states:

            if state not in closure:
                closure.add(state)
                stack.append(state)

    return closure
