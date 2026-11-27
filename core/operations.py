
from core.automaton import Automaton
from core.subset_construction import nfa_to_dfa
from core.completion import complete_dfa


def complement_automaton(automaton: Automaton) -> Automaton:

    # Convert NFA to DFA if necessary
    if automaton.automaton_type == "NFA":
        automaton = nfa_to_dfa(automaton)

    if automaton.automaton_type != "DFA":
        raise ValueError("Invalid automaton type")

    # Complete DFA before complement
    dfa = complete_dfa(automaton)

    # Swap final and non-final states
    new_final_states = dfa.states - dfa.final_states

    return Automaton(
        name=f"Complement of {automaton.name}",
        automaton_type="DFA",
        states=set(dfa.states),
        alphabet=set(dfa.alphabet),
        transitions={
            key: set(value)
            for key, value in dfa.transitions.items()
        },
        initial_state=dfa.initial_state,
        final_states=new_final_states
    )
