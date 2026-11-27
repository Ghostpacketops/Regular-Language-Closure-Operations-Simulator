
import pytest

from core.automaton import Automaton
from core.operations import complement_automaton
from core.dfa import simulate_dfa


@pytest.fixture
def even_zeros_dfa():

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
def incomplete_dfa():

    return Automaton(
        name="Incomplete DFA",
        automaton_type="DFA",
        states={"q0", "q1"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q1"}
        },
        initial_state="q0",
        final_states={"q1"}
    )


def test_complement_accepts_odd_zeros(even_zeros_dfa):

    result = complement_automaton(even_zeros_dfa)

    assert simulate_dfa(result, "0")["accepted"] is True
    assert simulate_dfa(result, "00")["accepted"] is False
    assert simulate_dfa(result, "000")["accepted"] is True


def test_complement_empty_string(even_zeros_dfa):

    result = complement_automaton(even_zeros_dfa)

    assert simulate_dfa(result, "")["accepted"] is False


def test_complement_of_incomplete_dfa(incomplete_dfa):

    result = complement_automaton(incomplete_dfa)

    assert "__DEAD__" in result.states

    assert simulate_dfa(result, "1")["accepted"] is True


def test_complement_is_complete(even_zeros_dfa):

    result = complement_automaton(even_zeros_dfa)

    for state in result.states:
        for symbol in result.alphabet:

            assert len(
                result.get_next_states(state, symbol)
            ) == 1


def test_complement_twice(even_zeros_dfa):

    first = complement_automaton(even_zeros_dfa)
    second = complement_automaton(first)

    words = ["", "0", "1", "00", "01", "101", "000"]

    for word in words:

        original = simulate_dfa(even_zeros_dfa, word)
        twice = simulate_dfa(second, word)

        assert original["accepted"] == twice["accepted"]


def test_complement_nfa():

    nfa = Automaton(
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

    result = complement_automaton(nfa)

    assert result.automaton_type == "DFA"
    assert simulate_dfa(result, "01")["accepted"] is False
    assert simulate_dfa(result, "111")["accepted"] is True


def test_invalid_symbol(even_zeros_dfa):

    result = complement_automaton(even_zeros_dfa)

    with pytest.raises(ValueError):
        simulate_dfa(result, "2")
