
import pytest

from core.automaton import Automaton
from core.closure import apply_closure_operation
from core.dfa import simulate_dfa


@pytest.fixture
def even_zeros():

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
def ends_with_one():

    return Automaton(
        name="Ends With One",
        automaton_type="DFA",
        states={"S", "T"},
        alphabet={"0", "1"},
        transitions={
            ("S", "0"): {"S"},
            ("S", "1"): {"T"},
            ("T", "0"): {"S"},
            ("T", "1"): {"T"}
        },
        initial_state="S",
        final_states={"T"}
    )


def test_union(even_zeros, ends_with_one):

    result = apply_closure_operation(
        "union", even_zeros, ends_with_one
    )

    assert simulate_dfa(result, "0")["accepted"] is False
    assert simulate_dfa(result, "1")["accepted"] is True
    assert simulate_dfa(result, "00")["accepted"] is True


def test_intersection(even_zeros, ends_with_one):

    result = apply_closure_operation(
        "intersection", even_zeros, ends_with_one
    )

    assert simulate_dfa(result, "1")["accepted"] is True
    assert simulate_dfa(result, "01")["accepted"] is False
    assert simulate_dfa(result, "001")["accepted"] is True


def test_difference(even_zeros, ends_with_one):

    result = apply_closure_operation(
        "difference", even_zeros, ends_with_one
    )

    assert simulate_dfa(result, "")["accepted"] is True
    assert simulate_dfa(result, "1")["accepted"] is False
    assert simulate_dfa(result, "00")["accepted"] is True


def test_complement(even_zeros):

    result = apply_closure_operation(
        "complement", even_zeros
    )

    assert simulate_dfa(result, "")["accepted"] is False
    assert simulate_dfa(result, "0")["accepted"] is True
    assert simulate_dfa(result, "00")["accepted"] is False


def test_invalid_operation(even_zeros):

    with pytest.raises(ValueError):
        apply_closure_operation(
            "symmetric_difference", even_zeros
        )


def test_missing_second_automaton(even_zeros):

    with pytest.raises(ValueError):
        apply_closure_operation(
            "union", even_zeros
        )


def test_complement_with_second_automaton(
    even_zeros, ends_with_one
):

    with pytest.raises(ValueError):
        apply_closure_operation(
            "complement", even_zeros, ends_with_one
        )


def test_operation_case_insensitive(
    even_zeros, ends_with_one
):

    result = apply_closure_operation(
        "UNION", even_zeros, ends_with_one
    )

    assert result.automaton_type == "DFA"
