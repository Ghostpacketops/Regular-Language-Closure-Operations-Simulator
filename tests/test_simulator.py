
import pytest

from core.automaton import Automaton
from core.simulator import simulate_automaton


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


def test_dfa_acceptance(even_zeros_dfa):

    result = simulate_automaton(even_zeros_dfa, "1001")

    assert result["accepted"] is True
    assert result["automaton_type"] == "DFA"
    assert result["final_states"] == ["E"]


def test_dfa_rejection(even_zeros_dfa):

    result = simulate_automaton(even_zeros_dfa, "10")

    assert result["accepted"] is False


def test_dfa_trace_length(even_zeros_dfa):

    result = simulate_automaton(even_zeros_dfa, "101")

    assert result["total_steps"] == 3
    assert len(result["trace"]) == 4


def test_dfa_remaining_input(even_zeros_dfa):

    result = simulate_automaton(even_zeros_dfa, "101")

    assert result["trace"][0]["remaining_input"] == "101"
    assert result["trace"][1]["remaining_input"] == "01"
    assert result["trace"][2]["remaining_input"] == "1"
    assert result["trace"][3]["remaining_input"] == ""


def test_nfa_acceptance(contains_01_nfa):

    result = simulate_automaton(contains_01_nfa, "101")

    assert result["accepted"] is True
    assert result["automaton_type"] == "NFA"


def test_nfa_multiple_active_states(contains_01_nfa):

    result = simulate_automaton(contains_01_nfa, "0")

    assert set(result["final_states"]) == {"q0", "q1"}


def test_nfa_trace_length(contains_01_nfa):

    result = simulate_automaton(contains_01_nfa, "101")

    assert result["total_steps"] == 3
    assert len(result["trace"]) == 4


def test_empty_string(even_zeros_dfa):

    result = simulate_automaton(even_zeros_dfa, "")

    assert result["accepted"] is True
    assert result["total_steps"] == 0


def test_invalid_symbol(even_zeros_dfa):

    with pytest.raises(ValueError):
        simulate_automaton(even_zeros_dfa, "102")


def test_invalid_automaton_type():

    automaton = Automaton(
        name="Invalid",
        automaton_type="DFA",
        states={"q0"},
        alphabet={"0"},
        transitions={},
        initial_state="q0",
        final_states={"q0"}
    )

    automaton.automaton_type = "PDA"

    with pytest.raises(ValueError):
        simulate_automaton(automaton, "0")
