
import pytest

from core.natural_language_generator import (
    generate_natural_language_automaton,
)
from core.simulator import simulate_automaton


def check(automaton, input_string):
    return simulate_automaton(
        automaton, input_string
    )["accepted"]


def test_does_not_contain_11():
    automaton = generate_natural_language_automaton(
        'Create a DFA over {0,1} that does not contain "11"'
    )

    assert check(automaton, "")
    assert check(automaton, "0")
    assert check(automaton, "10101")
    assert check(automaton, "110") is False
    assert check(automaton, "0110") is False


def test_does_not_contain_custom_sequence():
    automaton = generate_natural_language_automaton(
        'Create a DFA over {a,b} that does not contain "ab"'
    )

    assert check(automaton, "")
    assert check(automaton, "a")
    assert check(automaton, "bbbaaa")
    assert check(automaton, "aab") is False
    assert check(automaton, "abab") is False


def test_does_not_contain_longer_sequence():
    automaton = generate_natural_language_automaton(
        'Create a DFA over {0,1} that does not contain "000"'
    )

    assert check(automaton, "00")
    assert check(automaton, "1001001")
    assert check(automaton, "000") is False
    assert check(automaton, "10001") is False


def test_without_keyword():
    automaton = generate_natural_language_automaton(
        'Create a DFA over {0,1} without "101"'
    )

    assert check(automaton, "000")
    assert check(automaton, "111")
    assert check(automaton, "101") is False
    assert check(automaton, "11010") is False


def test_not_containing_keyword():
    automaton = generate_natural_language_automaton(
        'Create a DFA over {a,b} not containing "bb"'
    )

    assert check(automaton, "abab")
    assert check(automaton, "aaaa")
    assert check(automaton, "abb") is False


def test_missing_sequence_raises_error():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {0,1} that does not contain"
        )


def test_sequence_outside_alphabet_raises_error():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            'Create a DFA over {0,1} that does not contain "ab"'
        )
