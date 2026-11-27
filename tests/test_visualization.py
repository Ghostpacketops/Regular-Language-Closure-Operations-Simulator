
import pytest

from core.automaton import Automaton, EPSILON
from core.visualization import (
    generate_automaton_dot,
    state_label
)


@pytest.fixture
def sample_dfa():

    return Automaton(
        name="Even Zeros",
        automaton_type="DFA",
        states={"E", "O"},
        alphabet={"0", "1"},
        transitions={
            ("E", "0"): {"O"},
            ("E", "1"): {"E"},
            ("O", "0"): {"E"},
            ("O", "1"): {"O"}
        },
        initial_state="E",
        final_states={"E"}
    )


@pytest.fixture
def sample_nfa():

    return Automaton(
        name="Epsilon NFA",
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


def test_dot_generation(sample_dfa):

    dot = generate_automaton_dot(sample_dfa)

    assert dot.startswith("digraph Automaton")
    assert dot.strip().endswith("}")


def test_initial_state_indicator(sample_dfa):

    dot = generate_automaton_dot(sample_dfa)

    assert "start ->" in dot


def test_final_state_shape(sample_dfa):

    dot = generate_automaton_dot(sample_dfa)

    assert 'shape="doublecircle"' in dot


def test_all_states_present(sample_dfa):

    dot = generate_automaton_dot(sample_dfa)

    assert '"E"' in dot
    assert '"O"' in dot


def test_active_state_highlight(sample_dfa):

    dot = generate_automaton_dot(
        sample_dfa,
        active_states={"O"}
    )

    assert "#bfdbfe" in dot


def test_transition_highlight(sample_dfa):

    dot = generate_automaton_dot(
        sample_dfa,
        highlighted_transition=("E", "0", "O")
    )

    assert "#16a34a" in dot
    assert "penwidth=3" in dot


def test_epsilon_transition(sample_nfa):

    dot = generate_automaton_dot(sample_nfa)

    assert "ε" in dot


def test_frozenset_state_label():

    result = state_label(frozenset({"q0", "q1"}))

    assert result == "{q0, q1}"


def test_empty_subset_label():

    result = state_label(frozenset())

    assert result == "∅"


def test_nfa_visualization(sample_nfa):

    dot = generate_automaton_dot(
        sample_nfa,
        active_states={"q0", "q1"}
    )

    assert "digraph Automaton" in dot
    assert "#bfdbfe" in dot
    assert "ε" in dot
