
import pytest

from core.natural_language_generator import (
    generate_natural_language_automaton,
)
from core.simulator import simulate_automaton


def check(automaton, input_string):
    return simulate_automaton(
        automaton, input_string
    )["accepted"]


def test_strings_ending_with_01():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} ending with `01`"
    )

    assert check(automaton, "01")
    assert check(automaton, "101")
    assert check(automaton, "0001")
    assert check(automaton, "10") is False
    assert check(automaton, "11") is False


def test_strings_starting_with_ab():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {a,b} starting with `ab`"
    )

    assert check(automaton, "ab")
    assert check(automaton, "aba")
    assert check(automaton, "abb")
    assert check(automaton, "ba") is False


def test_strings_containing_11():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} containing `11`"
    )

    assert check(automaton, "11")
    assert check(automaton, "0110")
    assert check(automaton, "1011")
    assert check(automaton, "1010") is False


def test_even_number_of_zeros():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with an even number of zeros"
    )

    assert check(automaton, "")
    assert check(automaton, "11")
    assert check(automaton, "00")
    assert check(automaton, "0101")
    assert check(automaton, "001")
    assert check(automaton, "0") is False
    assert check(automaton, "01") is False


def test_odd_number_of_ones():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} with an odd number of ones"
    )

    assert check(automaton, "1")
    assert check(automaton, "111")
    assert check(automaton, "100")
    assert check(automaton, "101") is False
    assert check(automaton, "") is False
    assert check(automaton, "11") is False


def test_exact_length():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {a,b} of exactly 3 length"
    )

    assert check(automaton, "aaa")
    assert check(automaton, "aba")

    with pytest.raises(ValueError):
        check(automaton, "abc")

    assert check(automaton, "ab") is False
    assert check(automaton, "abab") is False


def test_minimum_length():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {a,b} of at least 2 length"
    )

    assert check(automaton, "ab")
    assert check(automaton, "aaaa")
    assert check(automaton, "a") is False
    assert check(automaton, "") is False


def test_strings_only_zero():
    automaton = generate_natural_language_automaton(
        "Create a DFA over {0,1} containing only 0"
    )

    assert check(automaton, "")
    assert check(automaton, "0")
    assert check(automaton, "000")
    assert check(automaton, "01") is False
    assert check(automaton, "1") is False


def test_invalid_symbol_in_sequence():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {0,1} ending with `ab`"
        )


def test_unsupported_prompt():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA that accepts palindromes"
        )


def test_empty_prompt():
    with pytest.raises(ValueError):
        generate_natural_language_automaton("")


def test_empty_alphabet():
    with pytest.raises(ValueError):
        generate_natural_language_automaton(
            "Create a DFA over {} ending with `01`"
        )
