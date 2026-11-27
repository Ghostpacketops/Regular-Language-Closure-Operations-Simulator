
from core.product import product_automaton
from core.operations import complement_automaton
from core.automaton import Automaton


SUPPORTED_OPERATIONS = {
    "union",
    "intersection",
    "complement",
    "difference"
}


def apply_closure_operation(
    operation: str,
    automaton_a: Automaton,
    automaton_b: Automaton = None
) -> Automaton:

    operation = operation.lower().strip()

    if operation not in SUPPORTED_OPERATIONS:
        raise ValueError(
            f"Unsupported operation: {operation}"
        )

    if operation == "complement":

        if automaton_b is not None:
            raise ValueError(
                "Complement requires only one automaton"
            )

        return complement_automaton(automaton_a)

    if automaton_b is None:
        raise ValueError(
            f"{operation} requires two automata"
        )

    return product_automaton(
        automaton_a,
        automaton_b,
        operation
    )
