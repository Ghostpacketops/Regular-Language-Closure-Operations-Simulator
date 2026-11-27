
import re

from core.automaton import Automaton


def parse_alphabet(prompt):
    """Extract an explicitly supplied alphabet."""

    if re.search(r"\{\s*\}", prompt):
        raise ValueError("The alphabet cannot be empty.")

    match = re.search(r"\{([^{}]+)\}", prompt)

    if match:
        symbols = {
            item.strip()
            for item in match.group(1).split(",")
            if item.strip()
        }
    else:
        symbols = {"0", "1"}

    if not symbols:
        raise ValueError("The alphabet cannot be empty.")

    if any(len(symbol) != 1 for symbol in symbols):
        raise ValueError(
            "Every alphabet symbol must be one character."
        )

    return symbols


def extract_sequence(prompt):
    """Extract a quoted or backtick-enclosed sequence."""

    patterns = [
        r"`([^`]+)`",
        r"'([^']+)'",
        r'"([^"]+)"',
    ]

    for pattern in patterns:
        match = re.search(pattern, prompt)

        if match:
            return match.group(1).strip()

    return None


def make_automaton(name, alphabet, states, transitions, final_states):
    """Construct and validate a complete DFA."""

    return Automaton(
        name=name,
        automaton_type="DFA",
        states=set(states),
        alphabet=set(alphabet),
        transitions=transitions,
        initial_state="q0",
        final_states=set(final_states),
    )


def generate_fixed_sequence_automaton(alphabet, sequence, mode):
    """Generate a DFA for starting, ending, containing or avoiding a sequence."""

    if not sequence:
        raise ValueError("Please specify a non-empty sequence.")

    if not set(sequence).issubset(alphabet):
        raise ValueError(
            f"The sequence '{sequence}' contains symbols "
            "outside the selected alphabet."
        )

    length = len(sequence)
    states = {f"q{i}" for i in range(length + 1)}
    transitions = {}

    if mode == "starts":
        dead_state = "dead"

        while dead_state in states:
            dead_state += "_"

        states.add(dead_state)

        for i in range(length + 1):
            for symbol in alphabet:
                if i < length and symbol == sequence[i]:
                    destination = f"q{i + 1}"
                elif i == length:
                    destination = f"q{length}"
                else:
                    destination = dead_state

                transitions[(f"q{i}", symbol)] = {destination}

        for symbol in alphabet:
            transitions[(dead_state, symbol)] = {dead_state}

        return make_automaton(
            f"Strings starting with {sequence}",
            alphabet,
            states,
            transitions,
            {f"q{length}"},
        )

    # Prefix automaton for ending, containing or avoiding a sequence.
    for i in range(length + 1):
        for symbol in alphabet:
            candidate = sequence[:i] + symbol
            prefix_length = 0

            for size in range(
                min(length, len(candidate)), -1, -1
            ):
                if candidate.endswith(sequence[:size]):
                    prefix_length = size
                    break

            transitions[(f"q{i}", symbol)] = {
                f"q{prefix_length}"
            }

    if mode in {"contains", "not_contains"}:
        for symbol in alphabet:
            transitions[(f"q{length}", symbol)] = {
                f"q{length}"
            }

        if mode == "contains":
            final_states = {f"q{length}"}
            name = f"Strings containing {sequence}"
        else:
            final_states = {
                f"q{i}" for i in range(length)
            }
            name = f"Strings not containing {sequence}"

    elif mode == "ends":
        final_states = {f"q{length}"}
        name = f"Strings ending with {sequence}"

    else:
        raise ValueError("Unsupported sequence condition.")

    return make_automaton(
        name,
        alphabet,
        states,
        transitions,
        final_states,
    )


def generate_count_automaton(alphabet, symbol, parity):
    """Generate a DFA for even or odd occurrences of a symbol."""

    if symbol not in alphabet:
        raise ValueError(
            f"Symbol '{symbol}' is not in the selected alphabet."
        )

    transitions = {}

    for state in ("q0", "q1"):
        for current_symbol in alphabet:
            if current_symbol == symbol:
                destination = "q1" if state == "q0" else "q0"
            else:
                destination = state

            transitions[(state, current_symbol)] = {destination}

    final_state = "q0" if parity == "even" else "q1"

    return make_automaton(
        f"Strings with {parity} number of {symbol}",
        alphabet,
        {"q0", "q1"},
        transitions,
        {final_state},
    )


def generate_occurrence_automaton(alphabet, symbol, count, mode):
    """Generate a DFA based on the number of symbol occurrences."""

    if count < 0:
        raise ValueError("Occurrence count cannot be negative.")

    if count > 100:
        raise ValueError("Maximum supported occurrence count is 100.")

    if symbol not in alphabet:
        raise ValueError(
            f"Symbol '{symbol}' is not in the selected alphabet."
        )

    states = {f"q{i}" for i in range(count + 1)}
    transitions = {}

    if mode in {"exactly", "at most"}:
        overflow_state = "dead"
        states.add(overflow_state)
    elif mode == "at least":
        overflow_state = f"q{count + 1}"
        states.add(overflow_state)
    else:
        raise ValueError("Unsupported occurrence condition.")

    for i in range(count + 1):
        for current_symbol in alphabet:
            if current_symbol == symbol:
                if i < count:
                    destination = f"q{i + 1}"
                else:
                    destination = overflow_state
            else:
                destination = f"q{i}"

            transitions[(f"q{i}", current_symbol)] = {
                destination
            }

    for current_symbol in alphabet:
        transitions[(overflow_state, current_symbol)] = {
            overflow_state
        }

    if mode == "exactly":
        final_states = {f"q{count}"}
    elif mode == "at least":
        final_states = {f"q{count}", overflow_state}
    else:
        final_states = {f"q{i}" for i in range(count + 1)}

    return make_automaton(
        f"Strings with {mode} {count} occurrences of {symbol}",
        alphabet,
        states,
        transitions,
        final_states,
    )


def generate_length_automaton(alphabet, length, mode):
    """Generate a DFA for exact or minimum string length."""

    if length < 0:
        raise ValueError("Length cannot be negative.")

    if length > 100:
        raise ValueError("Maximum supported length is 100.")

    states = {f"q{i}" for i in range(length + 1)}
    transitions = {}

    if mode == "exact":
        dead_state = "dead"
        states.add(dead_state)

        for i in range(length + 1):
            for symbol in alphabet:
                destination = (
                    f"q{i + 1}" if i < length else dead_state
                )
                transitions[(f"q{i}", symbol)] = {destination}

        for symbol in alphabet:
            transitions[(dead_state, symbol)] = {dead_state}

        final_states = {f"q{length}"}

    else:
        overflow_state = f"q{length + 1}"
        states.add(overflow_state)

        for i in range(length):
            for symbol in alphabet:
                transitions[(f"q{i}", symbol)] = {f"q{i + 1}"}

        for symbol in alphabet:
            transitions[(f"q{length}", symbol)] = {
                overflow_state
            }
            transitions[(overflow_state, symbol)] = {
                overflow_state
            }

        final_states = {f"q{length}", overflow_state}

    return make_automaton(
        f"Strings of {mode} length {length}",
        alphabet,
        states,
        transitions,
        final_states,
    )


def normalize_symbol(word):
    """Convert common English symbol names to characters."""

    names = {
        "zero": "0",
        "zeros": "0",
        "one": "1",
        "ones": "1",
    }

    return names.get(word, word)


def generate_natural_language_automaton(prompt):
    """Interpret a supported description and generate a DFA."""

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Please enter an automaton description.")

    text = prompt.lower().strip()
    alphabet = parse_alphabet(prompt)
    sequence = extract_sequence(prompt)

    # Strings containing only one symbol.
    only_match = re.search(
        r"\bonly\s+(zero|zeros|one|ones|[a-z0-9])\b",
        text,
    )

    if only_match:
        symbol = normalize_symbol(only_match.group(1))

        if symbol not in alphabet:
            raise ValueError(
                f"Symbol '{symbol}' is not in the selected alphabet."
            )

        states = {"q0", "dead"}
        transitions = {}

        for current_symbol in alphabet:
            destination = (
                "q0" if current_symbol == symbol else "dead"
            )
            transitions[("q0", current_symbol)] = {destination}
            transitions[("dead", current_symbol)] = {"dead"}

        return make_automaton(
            f"Strings containing only {symbol}",
            alphabet,
            states,
            transitions,
            {"q0"},
        )

    # Even or odd number of occurrences.
    parity_match = re.search(
        r"\b(even|odd)\s+number\s+of\s+"
        r"(zeros?|ones?|[a-z0-9])\b",
        text,
    )

    if parity_match:
        symbol = normalize_symbol(parity_match.group(2))

        return generate_count_automaton(
            alphabet,
            symbol,
            parity_match.group(1),
        )

    # Exactly, at least or at most N occurrences.
    occurrence_match = re.search(
        r"\b(exactly|at least|at most)\s+(\d+)\s+"
        r"(?:occurrences?\s+of\s+)?"
        r"(zeros?|ones?|[a-z0-9])\b",
        text,
    )

    if occurrence_match:
        mode = occurrence_match.group(1)
        count = int(occurrence_match.group(2))
        symbol = normalize_symbol(occurrence_match.group(3))

        return generate_occurrence_automaton(
            alphabet,
            symbol,
            count,
            mode,
        )

    # Strings that must NOT contain a sequence.
    not_contains_match = re.search(
        r"\b(?:does\s+not\s+contain|doesn't\s+contain|"
        r"do\s+not\s+contain|don't\s+contain|"
        r"not\s+containing|without)\b",
        text,
    )

    if not_contains_match:
        if sequence is None:
            raise ValueError(
                "Specify the forbidden sequence in quotes or backticks."
            )

        return generate_fixed_sequence_automaton(
            alphabet,
            sequence,
            "not_contains",
        )

    # Starting with a sequence.
    if re.search(
        r"\b(start|starting|begin|beginning)\s+with\b",
        text,
    ):
        if sequence is None:
            raise ValueError(
                "Specify the starting sequence in quotes or backticks."
            )

        return generate_fixed_sequence_automaton(
            alphabet, sequence, "starts"
        )

    # Ending with a sequence.
    if re.search(
        r"\b(end|ending|ends)\s+with\b",
        text,
    ):
        if sequence is None:
            raise ValueError(
                "Specify the ending sequence in quotes or backticks."
            )

        return generate_fixed_sequence_automaton(
            alphabet, sequence, "ends"
        )

    # Exact or minimum string length.
    length_match = re.search(
        r"\b(exactly|at least)\s+(\d+)\s+length\b",
        text,
    )

    if length_match:
        mode = (
            "exact"
            if length_match.group(1) == "exactly"
            else "minimum"
        )

        return generate_length_automaton(
            alphabet,
            int(length_match.group(2)),
            mode,
        )

    # Containing a sequence.
    if re.search(
        r"\b(contain|contains|containing)\b",
        text,
    ):
        if sequence is None:
            raise ValueError(
                "Specify the sequence in quotes or backticks."
            )

        return generate_fixed_sequence_automaton(
            alphabet, sequence, "contains"
        )

    raise ValueError(
        "This prompt is not supported yet. Try starting with, "
        "ending with, containing, not containing, even number, "
        "odd number, exactly N occurrences, at least N occurrences, "
        "at most N occurrences, exactly length, at least length, "
        "or only."
    )
