
import pytest

from core.automaton import Automaton
from core.product import product_automaton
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


# TEST 1: UNION
def test_union(even_zeros, ends_with_one):

    result = product_automaton(
        even_zeros, ends_with_one, "union"
    )

    assert result.automaton_type == "DFA"

    assert simulate_dfa(result, "")["accepted"] is True
    assert simulate_dfa(result, "1")["accepted"] is True
    assert simulate_dfa(result, "0")["accepted"] is False
    assert simulate_dfa(result, "10")["accepted"] is False
    assert simulate_dfa(result, "00")["accepted"] is True


# TEST 2: INTERSECTION
def test_intersection(even_zeros, ends_with_one):

    result = product_automaton(
        even_zeros, ends_with_one, "intersection"
    )

    assert simulate_dfa(result, "1")["accepted"] is True
    assert simulate_dfa(result, "0")["accepted"] is False
    assert simulate_dfa(result, "01")["accepted"] is False
    assert simulate_dfa(result, "001")["accepted"] is True


# TEST 3: DIFFERENCE (A - B)
def test_difference(even_zeros, ends_with_one):

    result = product_automaton(
        even_zeros, ends_with_one, "difference"
    )

    assert simulate_dfa(result, "")["accepted"] is True
    assert simulate_dfa(result, "1")["accepted"] is False
    assert simulate_dfa(result, "10")["accepted"] is False
    assert simulate_dfa(result, "00")["accepted"] is True
    assert simulate_dfa(result, "01")["accepted"] is False


# TEST 4: INVALID OPERATION
def test_invalid_operation(even_zeros, ends_with_one):

    with pytest.raises(ValueError):
        product_automaton(
            even_zeros, ends_with_one, "complement"
        )


# TEST 5: RESULT DFA MUST BE COMPLETE
def test_result_is_complete(even_zeros, ends_with_one):

    result = product_automaton(
        even_zeros, ends_with_one, "union"
    )

    for state in result.states:
        for symbol in result.alphabet:

            assert len(
                result.get_next_states(state, symbol)
            ) == 1


# TEST 6: DIFFERENT INPUT ALPHABETS
def test_different_alphabets():

    a = Automaton(
        name="A",
        automaton_type="DFA",
        states={"q0"},
        alphabet={"0"},
        transitions={
            ("q0", "0"): {"q0"}
        },
        initial_state="q0",
        final_states={"q0"}
    )

    b = Automaton(
        name="B",
        automaton_type="DFA",
        states={"p0"},
        alphabet={"1"},
        transitions={
            ("p0", "1"): {"p0"}
        },
        initial_state="p0",
        final_states={"p0"}
    )

    result = product_automaton(a, b, "intersection")

    assert result.alphabet == {"0", "1"}

    # Only the empty string belongs to both languages
    assert simulate_dfa(result, "")["accepted"] is True
    assert simulate_dfa(result, "01")["accepted"] is False
    assert simulate_dfa(result, "0")["accepted"] is False
    assert simulate_dfa(result, "1")["accepted"] is False


# TEST 7: NFA INPUT SUPPORT
def test_nfa_input(even_zeros):

    nfa = Automaton(
        name="Simple NFA",
        automaton_type="NFA",
        states={"q0", "q1"},
        alphabet={"0", "1"},
        transitions={
            ("q0", "0"): {"q0", "q1"},
            ("q0", "1"): {"q0"},
            ("q1", "1"): {"q1"}
        },
        initial_state="q0",
        final_states={"q1"}
    )

    result = product_automaton(
        nfa, even_zeros, "union"
    )

    assert result.automaton_type == "DFA"
    assert simulate_dfa(result, "1")["accepted"] is True


# TEST 8: PRODUCT STATES MUST BE STATE PAIRS
def test_product_states_are_pairs(even_zeros, ends_with_one):

    result = product_automaton(
        even_zeros, ends_with_one, "intersection"
    )

    for state in result.states:

        assert isinstance(state, tuple)
        assert len(state) == 2

        state_a, state_b = state

        assert state_a in even_zeros.states
        assert state_b in ends_with_one.states
