
import pytest

from core.automaton import Automaton, EPSILON
from core.nfa import simulate_nfa


@pytest.fixture
def contains_01_nfa():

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


def test_accepts_01(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "01")

    assert result["accepted"] is True


def test_accepts_101(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "101")

    assert result["accepted"] is True


def test_accepts_0011(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "0011")

    assert result["accepted"] is True


def test_rejects_111(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "111")

    assert result["accepted"] is False


def test_epsilon_transition(epsilon_nfa):

    result = simulate_nfa(epsilon_nfa, "0")

    assert result["accepted"] is True


def test_empty_string_rejected(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "")

    assert result["accepted"] is False


def test_invalid_symbol(contains_01_nfa):

    with pytest.raises(ValueError):
        simulate_nfa(contains_01_nfa, "012")


def test_multiple_active_states(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "0")

    assert set(result["final_states"]) == {"q0", "q1"}


def test_trace_length(contains_01_nfa):

    result = simulate_nfa(contains_01_nfa, "101")

    assert len(result["trace"]) == 4
