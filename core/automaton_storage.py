
import json
import uuid

from datetime import datetime
from pathlib import Path

from core.automaton import Automaton


# Local storage configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIRECTORY = PROJECT_ROOT / "data"
HISTORY_FILE = DATA_DIRECTORY / "automata_history.json"

MAX_SAVED_AUTOMATA = 8


def encode_state(state):
    """Convert composite states into JSON-compatible tagged values."""

    if isinstance(state, tuple):
        return {
            "__automaton_state_type__": "tuple",
            "items": [encode_state(item) for item in state]
        }

    if isinstance(state, frozenset):
        return {
            "__automaton_state_type__": "frozenset",
            "items": [
                encode_state(item)
                for item in sorted(state, key=repr)
            ]
        }

    return state


def decode_state(state):
    """Restore hashable states from JSON-compatible values."""

    if isinstance(state, list):
        # Backward compatibility with previously saved product states.
        return tuple(decode_state(item) for item in state)

    if isinstance(state, dict):
        state_type = state.get("__automaton_state_type__")

        if state_type == "tuple":
            return tuple(
                decode_state(item)
                for item in state["items"]
            )

        if state_type == "frozenset":
            return frozenset(
                decode_state(item)
                for item in state["items"]
            )

    return state


def serialize_automaton(automaton):
    """Convert an Automaton object into JSON-compatible data."""

    return {
        "name": automaton.name,
        "automaton_type": automaton.automaton_type,

        "states": [
            encode_state(state)
            for state in sorted(automaton.states, key=repr)
        ],

        "alphabet": sorted(automaton.alphabet),

        "initial_state": encode_state(
            automaton.initial_state
        ),

        "final_states": [
            encode_state(state)
            for state in sorted(automaton.final_states, key=repr)
        ],

        "transitions": [
            {
                "source": encode_state(source),
                "symbol": symbol,
                "destinations": [
                    encode_state(destination)
                    for destination in sorted(destinations, key=repr)
                ]
            }
            for (source, symbol), destinations
            in automaton.transitions.items()
        ]
    }


def deserialize_automaton(data):
    """Reconstruct and validate an Automaton from stored data."""

    states = {
        decode_state(state)
        for state in data["states"]
    }

    final_states = {
        decode_state(state)
        for state in data["final_states"]
    }

    initial_state = decode_state(data["initial_state"])

    transitions = {}

    for item in data["transitions"]:
        source = decode_state(item["source"])
        symbol = item["symbol"]

        destinations = {
            decode_state(destination)
            for destination in item["destinations"]
        }

        key = (source, symbol)
        transitions[key] = destinations

    return Automaton(
        name=data["name"],
        automaton_type=data["automaton_type"],
        states=states,
        alphabet=set(data["alphabet"]),
        transitions=transitions,
        initial_state=initial_state,
        final_states=final_states
    )


def read_history():
    """Read raw automaton history from the local JSON file."""

    if not HISTORY_FILE.exists():
        return []

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise ValueError("Invalid automaton history format.")

        return history

    except (json.JSONDecodeError, OSError, ValueError) as error:
        raise RuntimeError(
            f"Could not read automaton history: {error}"
        ) from error


def write_history(history):
    """Write automaton history safely to local storage."""

    DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)

    temporary_file = HISTORY_FILE.with_suffix(".tmp")

    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(
                history,
                file,
                indent=4,
                ensure_ascii=False
            )

        temporary_file.replace(HISTORY_FILE)

    except OSError as error:
        raise RuntimeError(
            f"Could not save automaton history: {error}"
        ) from error


def load_automaton_library():
    """Load saved automata, newest first."""

    history = read_history()
    library = []

    for record in history:
        automaton = deserialize_automaton(record["automaton"])

        library.append({
            "id": record["id"],
            "created_at": record["created_at"],
            "automaton": automaton
        })

    return library


def save_automaton(automaton):
    """
    Save a new automaton.

    Newest automaton is placed first.
    Only the latest eight automata are retained.
    """

    history = read_history()

    record = {
        "id": uuid.uuid4().hex,
        "created_at": datetime.now().astimezone().isoformat(),
        "automaton": serialize_automaton(automaton)
    }

    history.insert(0, record)

    history = history[:MAX_SAVED_AUTOMATA]

    write_history(history)

    return record["id"]


def delete_automaton(automaton_id):
    """Delete a saved automaton using its unique ID."""

    history = read_history()

    updated_history = [
        record
        for record in history
        if record["id"] != automaton_id
    ]

    if len(updated_history) == len(history):
        return False

    write_history(updated_history)

    return True


def clear_automaton_library():
    """Clear all saved automata."""

    write_history([])
