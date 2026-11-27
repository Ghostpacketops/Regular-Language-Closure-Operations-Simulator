
import pytest

from core.automaton import Automaton
from core.completion import complete_dfa
from core.dfa import simulate_dfa


@pytest.fixture
def incomplete_dfa():

    return Automaton(
        name="Incomplete DFA",
        automaton_type="DFA",
        states={"q0", "q1"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q1"},
            ("q1", "0"): {"q0"}
        },
        initial_state="q0",
        final_states={"q1"}
    )


@pytest.fixture
def complete_example():

    return Automaton(
        name="Complete DFA",
        automaton_type="DFA",
        states={"q0", "q1"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q1"},
            ("q0", "1"): {"q0"},
            ("q1", "0"): {"q0"},
            ("q1", "1"): {"q1"}
        },
        initial_state="q0",
        final_states={"q1"}
    )


def test_dead_state_created(incomplete_dfa):

    result = complete_dfa(incomplete_dfa)

    assert "__DEAD__" in result.states


def test_all_transitions_present(incomplete_dfa):

    result = complete_dfa(incomplete_dfa)

    for state in result.states:
        for symbol in result.alphabet:

            destinations = result.get_next_states(
                state, symbol
            )

            assert len(destinations) == 1


def test_dead_state_loops(incomplete_dfa):

    result = complete_dfa(incomplete_dfa)

    for symbol in result.alphabet:
        assert result.get_next_states(
            "__DEAD__", symbol
        ) == {"__DEAD__"}


def test_existing_complete_dfa(complete_example):

    result = complete_dfa(complete_example)

    assert result.states == complete_example.states


def test_language_preserved(incomplete_dfa):

    completed = complete_dfa(incomplete_dfa)

    words = [
        "", "0", "1", "00", "01",
        "10", "11", "001", "101", "111"
    ]

    for word in words:

        original = simulate_dfa(incomplete_dfa, word)
        converted = simulate_dfa(completed, word)

        assert original["accepted"] == converted["accepted"]


def test_nfa_rejected():

    nfa = Automaton(
        name="Simple NFA",
        automaton_type="NFA",
        states={"q0"},
        alphabet={"0"},
        transitions={},
        initial_state="q0",
        final_states={"q0"}
    )

    with pytest.raises(ValueError):
        complete_dfa(nfa)
