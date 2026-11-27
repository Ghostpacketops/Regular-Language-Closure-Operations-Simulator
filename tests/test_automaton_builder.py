
import pytest

from core.automaton import Automaton, EPSILON
from ui.automaton_builder import (
    parse_items,
    parse_transitions,
    build_automaton
)


def test_parse_items():
    result = parse_items("q0, q1, q2")
    assert result == {"q0", "q1", "q2"}


def test_parse_items_removes_duplicates():
    result = parse_items("q0, q1, q0")
    assert result == {"q0", "q1"}


def test_parse_dfa_transitions():
    result = parse_transitions(
        "q0,0,q1\nq0,1,q0",
        "DFA"
    )

    assert result == {
        ("q0", "0"): {"q1"},
        ("q0", "1"): {"q0"}
    }


def test_parse_nfa_multiple_destinations():
    result = parse_transitions(
        "q0,0,q0|q1",
        "NFA"
    )

    assert result[("q0", "0")] == {"q0", "q1"}


def test_parse_epsilon_transition():
    result = parse_transitions(
        f"q0,{EPSILON},q1",
        "NFA"
    )

    assert result[("q0", EPSILON)] == {"q1"}


def test_dfa_multiple_destinations_rejected():
    with pytest.raises(ValueError):
        parse_transitions(
            "q0,0,q0|q1",
            "DFA"
        )


def test_malformed_transition_rejected():
    with pytest.raises(ValueError):
        parse_transitions(
            "q0,0",
            "DFA"
        )


def test_duplicate_transition_rejected():
    with pytest.raises(ValueError):
        parse_transitions(
            "q0,0,q1\nq0,0,q2",
            "NFA"
        )


def test_build_valid_dfa():

    result = build_automaton(
        "Even Zeros",
        "DFA",
        "q0,q1",
        "0,1",
        "q0",
        "q0",
        "q0,0,q1\nq0,1,q0\nq1,0,q0\nq1,1,q1"
    )

    assert isinstance(result, Automaton)
    assert result.automaton_type == "DFA"
    assert result.initial_state == "q0"
    assert result.final_states == {"q0"}


def test_build_valid_nfa():

    result = build_automaton(
        "Contains 01",
        "NFA",
        "q0,q1,q2",
        "0,1",
        "q0",
        "q2",
        "q0,0,q0|q1\nq0,1,q0\nq1,1,q2"
    )

    assert result.automaton_type == "NFA"
    assert result.transitions[("q0", "0")] == {"q0", "q1"}


def test_invalid_initial_state():

    with pytest.raises(ValueError):
        build_automaton(
            "Invalid DFA",
            "DFA",
            "q0,q1",
            "0,1",
            "q5",
            "q1",
            "q0,0,q1"
        )


def test_invalid_destination_state():

    with pytest.raises(ValueError):
        build_automaton(
            "Invalid DFA",
            "DFA",
            "q0,q1",
            "0,1",
            "q0",
            "q1",
            "q0,0,q5"
        )


def test_epsilon_rejected_for_dfa():

    with pytest.raises(ValueError):
        build_automaton(
            "Invalid DFA",
            "DFA",
            "q0,q1",
            "0,1",
            "q0",
            "q1",
            f"q0,{EPSILON},q1"
        )


def test_invalid_alphabet_symbol():

    with pytest.raises(ValueError):
        build_automaton(
            "Invalid DFA",
            "DFA",
            "q0,q1",
            "0,10",
            "q0",
            "q1",
            "q0,0,q1"
        )
