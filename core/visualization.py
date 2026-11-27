
import json

from core.automaton import Automaton, EPSILON


def state_label(state):
    """Convert automaton states into readable labels."""

    if isinstance(state, frozenset):
        if not state:
            return "∅"

        values = sorted(state, key=repr)
        return "{" + ", ".join(map(str, values)) + "}"

    return str(state)


def generate_automaton_dot(
    automaton: Automaton,
    active_states=None,
    highlighted_transition=None,
    highlighted_transitions=None
):
    """
    Generate a Graphviz DOT diagram.

    highlighted_transition format:
        (source_state, input_symbol, destination_state)

    highlighted_transitions format:
        {
            (source_state, input_symbol, destination_state),
            ...
        }
    """

    active_states = set(active_states or [])

    highlighted_edges = set(highlighted_transitions or [])

    if highlighted_transition is not None:
        highlighted_edges.add(highlighted_transition)

    state_ids = {
        state: f"state_{index}"
        for index, state in enumerate(
            sorted(automaton.states, key=repr)
        )
    }

    lines = [
        "digraph Automaton {",
        '    rankdir="LR";',
        '    bgcolor="white";',
        '    node [fontname="Arial", style="filled", '
        'fillcolor="white", color="#334155"];',
        '    edge [fontname="Arial", color="#64748b"];',
        '    start [shape=point, width=0.15, label=""];'
    ]

    # Initial state indicator
    lines.append(
        f'    start -> {state_ids[automaton.initial_state]};'
    )

    # Generate states
    for state in sorted(automaton.states, key=repr):

        node_id = state_ids[state]
        label = json.dumps(state_label(state), ensure_ascii=False)

        attributes = [
            f"label={label}",
            'shape="doublecircle"'
            if state in automaton.final_states
            else 'shape="circle"'
        ]

        if state == automaton.initial_state:
            attributes.append('color="#2563eb"')
            attributes.append("penwidth=2")

        if state in active_states:
            attributes.append('fillcolor="#bfdbfe"')
            attributes.append("style=filled")

        lines.append(
            f"    {node_id} [{', '.join(attributes)}];"
        )

    # Group transitions between the same pair of states
    grouped_edges = {}

    for (source, symbol), destinations in automaton.transitions.items():

        for destination in destinations:

            key = (source, destination)

            grouped_edges.setdefault(key, []).append(symbol)

    # Generate transition arrows
    for (source, destination), symbols in sorted(
        grouped_edges.items(),
        key=lambda item: (
            repr(item[0][0]),
            repr(item[0][1])
        )
    ):

        labels = sorted(
            [
                "ε" if symbol == EPSILON else str(symbol)
                for symbol in symbols
            ]
        )

        edge_label = ", ".join(labels)

        attributes = [
            f"label={json.dumps(edge_label, ensure_ascii=False)}"
        ]

        # Check whether any transition on this edge is highlighted
        is_highlighted = any(
            (
                source == highlight_source
                and destination == highlight_destination
                and highlight_symbol in symbols
            )
            for (
                highlight_source,
                highlight_symbol,
                highlight_destination
            ) in highlighted_edges
        )

        if is_highlighted:
            attributes.append('color="#16a34a"')
            attributes.append("penwidth=3")
            attributes.append('fontcolor="#16a34a"')

        lines.append(
            f"    {state_ids[source]} -> "
            f"{state_ids[destination]} "
            f"[{', '.join(attributes)}];"
        )

    lines.append("}")

    return "\n".join(lines)
