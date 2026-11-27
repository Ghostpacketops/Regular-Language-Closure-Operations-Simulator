
import pytest

from core.automaton import Automaton, EPSILON
from core.epsilon_closure import epsilon_closure


@pytest.fixture
def epsilon_nfa():

    return Automaton(
        name="Epsilon NFA",
        automaton_type="NFA",

        states={"q0", "q1", "q2", "q3"},
        alphabet={"0", "1"},

        transitions={
            ("q0", EPSILON): {"q1"},
            ("q1", EPSILON): {"q2"},
            ("q2", EPSILON): {"q3"}
        },

        initial_state="q0",
        final_states={"q3"}
    )


def test_closure_of_q0(epsilon_nfa):

    result = epsilon_closure(epsilon_nfa, {"q0"})

    assert result == {"q0", "q1", "q2", "q3"}


def test_closure_of_q1(epsilon_nfa):

    result = epsilon_closure(epsilon_nfa, {"q1"})

    assert result == {"q1", "q2", "q3"}


def test_closure_of_q3(epsilon_nfa):

    result = epsilon_closure(epsilon_nfa, {"q3"})

    assert result == {"q3"}


def test_multiple_states(epsilon_nfa):

    result = epsilon_closure(
        epsilon_nfa, {"q0", "q3"}
    )

    assert result == {"q0", "q1", "q2", "q3"}


def test_epsilon_cycle():

    nfa = Automaton(
        name="Epsilon Cycle",
        automaton_type="NFA",
        states={"q0", "q1"},
        alphabet={"0"},
        transitions={
            ("q0", EPSILON): {"q1"},
            ("q1", EPSILON): {"q0"}
        },
        initial_state="q0",
        final_states={"q1"}
    )

    result = epsilon_closure(nfa, {"q0"})

    assert result == {"q0", "q1"}


def test_unknown_state(epsilon_nfa):

    with pytest.raises(ValueError):
        epsilon_closure(epsilon_nfa, {"q9"})


def test_dfa_rejected():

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
        epsilon_closure(dfa, {"q0"})

