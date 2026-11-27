
from collections import deque

from core.automaton import Automaton
from core.completion import complete_dfa
from core.subset_construction import nfa_to_dfa


def normalize_alphabet(dfa: Automaton, alphabet: set[str]) -> Automaton:
    """Complete a DFA over a common alphabet."""

    transitions = {
        key: set(value)
        for key, value in dfa.transitions.items()
    }

    states = set(dfa.states)

    missing = [
        (state, symbol)
        for state in states
        for symbol in alphabet
        if not transitions.get((state, symbol))
    ]

    if not missing:
        return Automaton(
            name=dfa.name,
            automaton_type="DFA",
            states=states,
            alphabet=set(alphabet),
            transitions=transitions,
            initial_state=dfa.initial_state,
            final_states=set(dfa.final_states)
        )

    if all(isinstance(state, frozenset) for state in states):
        dead_state = frozenset()
    else:
        dead_state = "__DEAD__"
        while dead_state in states:
            dead_state += "_"

    states.add(dead_state)

    for state, symbol in missing:
        transitions[(state, symbol)] = {dead_state}

    for symbol in alphabet:
        transitions[(dead_state, symbol)] = {dead_state}

    return Automaton(
        name=dfa.name,
        automaton_type="DFA",
        states=states,
        alphabet=set(alphabet),
        transitions=transitions,
        initial_state=dfa.initial_state,
        final_states=set(dfa.final_states)
    )


def prepare_dfa(automaton: Automaton, alphabet: set[str]) -> Automaton:

    if automaton.automaton_type == "NFA":
        automaton = nfa_to_dfa(automaton)

    completed = complete_dfa(automaton)

    return normalize_alphabet(completed, alphabet)


def product_automaton(
    automaton_a: Automaton,
    automaton_b: Automaton,
    operation: str
) -> Automaton:

    if operation not in {"union", "intersection", "difference"}:
        raise ValueError("Invalid product operation")

    common_alphabet = automaton_a.alphabet | automaton_b.alphabet

    a = prepare_dfa(automaton_a, common_alphabet)
    b = prepare_dfa(automaton_b, common_alphabet)

    initial = (a.initial_state, b.initial_state)

    queue = deque([initial])
    visited = {initial}

    transitions = {}
    final_states = set()

    while queue:

        current_a, current_b = queue.popleft()
        current_pair = (current_a, current_b)

        a_final = current_a in a.final_states
        b_final = current_b in b.final_states

        if operation == "union":
            accepting = a_final or b_final

        elif operation == "intersection":
            accepting = a_final and b_final

        else:
            accepting = a_final and not b_final

        if accepting:
            final_states.add(current_pair)

        for symbol in sorted(common_alphabet):

            next_a = next(iter(a.get_next_states(current_a, symbol)))
            next_b = next(iter(b.get_next_states(current_b, symbol)))

            next_pair = (next_a, next_b)

            transitions[(current_pair, symbol)] = {next_pair}

            if next_pair not in visited:
                visited.add(next_pair)
                queue.append(next_pair)

    return Automaton(
        name=f"{a.name} {operation} {b.name}",
        automaton_type="DFA",
        states=visited,
        alphabet=common_alphabet,
        transitions=transitions,
        initial_state=initial,
        final_states=final_states
    )
