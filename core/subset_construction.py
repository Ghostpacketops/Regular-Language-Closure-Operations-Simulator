
from collections import deque

from core.automaton import Automaton
from core.epsilon_closure import epsilon_closure


def nfa_to_dfa(nfa: Automaton) -> Automaton:

    if nfa.automaton_type != "NFA":
        raise ValueError("Input must be an NFA")

    initial = frozenset(
        epsilon_closure(nfa, {nfa.initial_state})
    )

    queue = deque([initial])
    visited = {initial}

    transitions = {}
    final_states = set()

    while queue:

        current = queue.popleft()

        # A subset is final if it contains an NFA final state
        if current & nfa.final_states:
            final_states.add(current)

        for symbol in sorted(nfa.alphabet):

            reachable = set()

            for state in current:
                reachable.update(
                    nfa.get_next_states(state, symbol)
                )

            next_subset = frozenset(
                epsilon_closure(nfa, reachable)
            )

            transitions[(current, symbol)] = {next_subset}

            if next_subset not in visited:
                visited.add(next_subset)
                queue.append(next_subset)

    return Automaton(
        name=f"{nfa.name} - Converted DFA",
        automaton_type="DFA",
        states=visited,
        alphabet=set(nfa.alphabet),
        transitions=transitions,
        initial_state=initial,
        final_states=final_states
    )
