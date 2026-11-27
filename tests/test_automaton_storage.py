
import pytest

from core.automaton import Automaton, EPSILON
from core import automaton_storage as storage


@pytest.fixture
def sample_automaton():
    return Automaton(
        name="Aviral Test NFA",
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
def temporary_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "DATA_DIRECTORY",
        tmp_path / "data"
    )

    monkeypatch.setattr(
        storage,
        "HISTORY_FILE",
        tmp_path / "data" / "automata_history.json"
    )


def test_save_and_load_automaton(sample_automaton, temporary_storage):
    storage.save_automaton(sample_automaton)

    library = storage.load_automaton_library()

    assert len(library) == 1

    loaded = library[0]["automaton"]

    assert loaded.name == sample_automaton.name
    assert loaded.automaton_type == "NFA"
    assert loaded.states == sample_automaton.states
    assert loaded.alphabet == sample_automaton.alphabet
    assert loaded.initial_state == sample_automaton.initial_state
    assert loaded.final_states == sample_automaton.final_states
    assert loaded.transitions == sample_automaton.transitions


def test_latest_automaton_appears_first(sample_automaton, temporary_storage):
    first = sample_automaton

    second = Automaton(
        name="Second Automaton",
        automaton_type="DFA",
        states={"a", "b"},
        alphabet={"0", "1"},
        transitions={
            ("a", "0"): {"a"},
            ("a", "1"): {"b"},
            ("b", "0"): {"a"},
            ("b", "1"): {"b"}
        },
        initial_state="a",
        final_states={"b"}
    )

    storage.save_automaton(first)
    storage.save_automaton(second)

    library = storage.load_automaton_library()

    assert library[0]["automaton"].name == "Second Automaton"
    assert library[1]["automaton"].name == first.name


def test_only_latest_eight_are_kept(sample_automaton, temporary_storage):
    for index in range(10):
        automaton = Automaton(
            name=f"Automaton {index}",
            automaton_type="DFA",
            states={"q0"},
            alphabet={"0"},
            transitions={("q0", "0"): {"q0"}},
            initial_state="q0",
            final_states={"q0"}
        )

        storage.save_automaton(automaton)

    library = storage.load_automaton_library()

    assert len(library) == 8
    assert library[0]["automaton"].name == "Automaton 9"
    assert library[-1]["automaton"].name == "Automaton 2"


def test_delete_automaton(sample_automaton, temporary_storage):
    automaton_id = storage.save_automaton(sample_automaton)

    assert storage.delete_automaton(automaton_id) is True
    assert storage.load_automaton_library() == []


def test_delete_nonexistent_automaton(temporary_storage):
    assert storage.delete_automaton("invalid-id") is False


def test_clear_library(sample_automaton, temporary_storage):
    storage.save_automaton(sample_automaton)

    storage.clear_automaton_library()

    assert storage.load_automaton_library() == []


def test_empty_library(temporary_storage):
    assert storage.load_automaton_library() == []


def test_epsilon_transition_is_preserved(temporary_storage):
    automaton = Automaton(
        name="Epsilon NFA",
        automaton_type="NFA",
        states={"q0", "q1"},
        alphabet={"0"},
        transitions={
            ("q0", EPSILON): {"q1"},
            ("q1", "0"): {"q1"}
        },
        initial_state="q0",
        final_states={"q1"}
    )

    storage.save_automaton(automaton)

    loaded = storage.load_automaton_library()[0]["automaton"]

    assert loaded.transitions == automaton.transitions
    assert ("q0", EPSILON) in loaded.transitions
