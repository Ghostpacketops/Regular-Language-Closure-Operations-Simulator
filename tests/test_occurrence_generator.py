
import pytest

from core.natural_language_generator import (
    generate_natural_language_automaton,
)
from core.simulator import simulate_automaton


def check(automaton, input_string):
    return simulate_automaton(
        automaton, input_string
    )["accepted"]


def test_exactly_two_zeros():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with exactly 2 zeros"
    )

    assert check(automaton, "0101")
    assert check(automaton, "001")
    assert check(automaton, "100")
    assert check(automaton, "10100") is False
    assert check(automaton, "11") is False
    assert check(automaton, "000") is False


def test_at_least_three_ones():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with at least 3 ones"
    )

    assert check(automaton, "111")
    assert check(automaton, "10101")
    assert check(automaton, "11111")
    assert check(automaton, "11") is False


def test_at_most_one_zero():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with at most 1 zero"
    )

    assert check(automaton, "")
    assert check(automaton, "1")
    assert check(automaton, "101")
    assert check(automaton, "00") is False
    assert check(automaton, "010") is False


def test_exactly_two_custom_symbols():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {a,b} with exactly 2 occurrences of a"
    )

    assert check(automaton, "aab")
    assert check(automaton, "aba")
    assert check(automaton, "baa")
    assert check(automaton, "bbb") is False
    assert check(automaton, "aaa") is False


def test_at_least_two_custom_symbols():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {a,b} with at least 2 occurrences of b"
    )

    assert check(automaton, "bb")
    assert check(automaton, "abb")
    assert check(automaton, "baba")
    assert check(automaton, "aab") is False


def test_at_most_zero_ones():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with at most 0 ones"
    )

    assert check(automaton, "")
    assert check(automaton, "000")
    assert check(automaton, "1") is False
    assert check(automaton, "101") is False


def test_invalid_count_symbol():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {a,b} with exactly 2 zeros"
        )


def test_negative_occurrences_are_not_supported():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {0,1} with exactly -2 zeros"
        )


def test_count_limit():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {0,1} with exactly 101 zeros"
        )
