
import pytest

from core.dfa import simulate_dfa
from core.automaton import Automaton


@pytest.fixture
def even_zeros_dfa():

    return Automaton(
        name="Even Zeros DFA",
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


def test_empty_string(even_zeros_dfa):

    result = simulate_dfa(even_zeros_dfa, "")

    assert result["accepted"] is True
    assert result["final_state"] == "E"


def test_even_number_of_zeros(even_zeros_dfa):

    result = simulate_dfa(even_zeros_dfa, "10100")

    assert result["accepted"] is False


def test_odd_number_of_zeros(even_zeros_dfa):

    result = simulate_dfa(even_zeros_dfa, "101")

    assert result["accepted"] is False


def test_even_zeros_acceptance(even_zeros_dfa):

    result = simulate_dfa(even_zeros_dfa, "1001")

    assert result["accepted"] is True


def test_invalid_symbol(even_zeros_dfa):

    with pytest.raises(ValueError):
        simulate_dfa(even_zeros_dfa, "102")


def test_execution_trace(even_zeros_dfa):

    result = simulate_dfa(even_zeros_dfa, "01")

    assert len(result["trace"]) == 3
    assert result["trace"][1]["next_state"] == "O"
    assert result["trace"][2]["next_state"] == "O"
