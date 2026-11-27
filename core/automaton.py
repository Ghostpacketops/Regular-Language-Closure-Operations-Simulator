
from dataclasses import dataclass, field

EPSILON = "ε"


@dataclass
class Automaton:
    states: set[str]
    alphabet: set[str]
    transitions: dict[tuple[str, str], set[str]]
    initial_state: str
    final_states: set[str]
    automaton_type: str = "DFA"
    name: str = "Automaton"

    def __post_init__(self):
        self.validate()

    def validate(self):
        if self.automaton_type not in {"DFA", "NFA"}:
            raise ValueError("Automaton type must be DFA or NFA")

        if not self.states:
            raise ValueError("Automaton must have at least one state")

        if self.initial_state not in self.states:
            raise ValueError("Initial state must belong to states")

        if not self.final_states.issubset(self.states):
            raise ValueError("Final states must belong to states")

        if EPSILON in self.alphabet:
            raise ValueError("Epsilon cannot be an alphabet symbol")

        if any(not symbol or len(symbol) != 1 for symbol in self.alphabet):
            raise ValueError("Alphabet symbols must be single characters")

        for (state, symbol), destinations in self.transitions.items():
            if state not in self.states:
                raise ValueError(f"Unknown source state: {state}")

            if symbol not in self.alphabet and not (
                self.automaton_type == "NFA" and symbol == EPSILON
            ):
                raise ValueError(f"Invalid transition symbol: {symbol}")

            if not destinations.issubset(self.states):
                raise ValueError("Transition contains unknown destination")

            if self.automaton_type == "DFA" and len(destinations) > 1:
                raise ValueError("DFA cannot have multiple destinations")

        return True

    def get_next_states(self, state: str, symbol: str) -> set[str]:
        return self.transitions.get((state, symbol), set())

    def is_final(self, state: str) -> bool:
        return state in self.final_states

    def summary(self) -> dict:
        return {
            "name": self.name,
            "type": self.automaton_type,
            "states": sorted(self.states),
            "alphabet": sorted(self.alphabet),
            "initial_state": self.initial_state,
            "final_states": sorted(self.final_states),
            "transitions": len(self.transitions),
        }
