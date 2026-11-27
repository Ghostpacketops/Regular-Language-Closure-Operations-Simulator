
import pytest

from core.automaton import Automaton, EPSILON
from core.nfa import simulate_nfa
from core.dfa import simulate_dfa
from core.subset_construction import nfa_to_dfa


@pytest.fixture
def sample_nfa():

    return Automaton(
        name="Contains 01",
        automaton_type="NFA",

        states={"q0", "q1", "q2"},
        alphabet={"0", "1"},

        transitions={
            ("q0", "0"): {"q0", "q1"},
            ("q0", "1"): {"q0"},
            ("q1", "1"): {"q2"},
            ("q2", "0"): {"q2"},
            ("q2", "1"): {"q2"}
        },

        initial_state="q0",
        final_states={"q2"}
    )


@pytest.fixture
def epsilon_nfa():

    return Automaton(
        name="Epsilon Example",
        automaton_type="NFA",
        states={"q0", "q1", "q2"},
        alphabet={"0", "1"},
        transitions={
            ("q0", EPSILON): {"q1"},
            ("q1", "0"): {"q2"}
        },
        initial_state="q0",
        final_states={"q2"}
    )


def test_conversion_type(sample_nfa):

    dfa = nfa_to_dfa(sample_nfa)

    assert dfa.automaton_type == "DFA"


def test_initial_state(sample_nfa):

    dfa = nfa_to_dfa(sample_nfa)

    assert dfa.initial_state == frozenset({"q0"})


def test_final_states(sample_nfa):

    dfa = nfa_to_dfa(sample_nfa)

    assert all(
        state & sample_nfa.final_states
        for state in dfa.final_states
    )


def test_all_transitions_deterministic(sample_nfa):

    dfa = nfa_to_dfa(sample_nfa)

    for destinations in dfa.transitions.values():
        assert len(destinations) == 1


def test_epsilon_conversion(epsilon_nfa):

    dfa = nfa_to_dfa(epsilon_nfa)

    assert dfa.initial_state == frozenset({"q0", "q1"})


def test_language_equivalence(sample_nfa):

    dfa = nfa_to_dfa(sample_nfa)

    test_strings = [
        "",
        "0",
        "1",
        "01",
        "101",
        "0011",
        "111",
        "01010",
        "000"
    ]

    for word in test_strings:

        nfa_result = simulate_nfa(sample_nfa, word)
        dfa_result = simulate_dfa(dfa, word)

        assert nfa_result["accepted"] == dfa_result["accepted"], (
            f"Mismatch for input: {word}"
        )


def test_non_nfa_rejected():

    dfa = Automaton(
        name="Simple DFA",
        automaton_type="DFA",
        states={"q0"},
        alphabet={"0"},
        transitions={},
        initial_state="q0",
        final_states={"q0"}
    )

    with pytest.raises(ValueError):
        nfa_to_dfa(dfa)
