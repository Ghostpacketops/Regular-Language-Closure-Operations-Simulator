
import pytest

from core.automaton import Automaton, EPSILON


def test_valid_dfa():
    dfa = Automaton(
        states={"q0", "q1"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q0"},
            ("q0", "1"): {"q1"},
            ("q1", "0"): {"q0"},
            ("q1", "1"): {"q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert dfa.validate()
    assert dfa.get_next_states("q0", "1") == {"q1"}
    assert dfa.is_final("q1")
    assert not dfa.is_final("q0")


def test_valid_nfa_with_epsilon():
    nfa = Automaton(
        states={"q0", "q1"},
        alphabet={"a"},
        transitions={
            ("q0", EPSILON): {"q1"},
            ("q0", "a"): {"q0", "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        automaton_type="NFA",
    )

    assert nfa.validate()
    assert nfa.get_next_states("q0", EPSILON) == {"q1"}


def test_invalid_initial_state():
    with pytest.raises(ValueError):
        Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={},
            initial_state="q5",
            final_states=set(),
        )


def test_invalid_dfa_transition():
    with pytest.raises(ValueError):
        Automaton(
            states={"q0", "q1"},
            alphabet={"a"},
            transitions={
                ("q0", "a"): {"q0", "q1"},
            },
            initial_state="q0",
            final_states={"q1"},
        )


def test_dfa_rejects_epsilon_transition():
    with pytest.raises(ValueError):
        Automaton(
            states={"q0"},
            alphabet={"a"},
            transitions={
                ("q0", EPSILON): {"q0"},
            },
            initial_state="q0",
            final_states={"q0"},
        )
