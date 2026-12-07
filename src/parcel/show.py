"""`parcel show traces/2026-11-21.jsonl`: print saved conversations in a form you can read.

A trace file holds one conversation per line, as JSON. That's easy for evals to read and hard for
people, so this prints each conversation as plain text: what the customer said, which articles the
search found, every tool call, what Parcel replied, and the end state (what actually happened).
An empty reply is printed as "(empty reply)", because a blank line is easy to miss.
"""

import json
import textwrap
from pathlib import Path

LABEL_WIDTH = 11  # "end state  " lines everything up in one column
WIDTH = 100


def _line(label: str, text: str) -> str:
    """One labelled line, with long text wrapped under itself rather than under the label."""
    indent = " " * LABEL_WIDTH
    wrapped = textwrap.fill(
        text, width=WIDTH, initial_indent=label.ljust(LABEL_WIDTH), subsequent_indent=indent
    )
    return wrapped or label


def _short(text: str, limit: int = 70) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _result(result: str) -> str:
    """The part of a tool's result a reader needs, not the whole JSON reply."""
    try:
        data = json.loads(result)
    except (TypeError, ValueError):
        return _short(result)  # errors come back as plain sentences
    if not isinstance(data, dict):
        return _short(result)
    if "ticket_id" in data:
        return f"ticket {data['ticket_id']}"
    if "refund_id" in data:
        return f"refund {data['refund_id']}, £{data.get('amount_gbp', 0):.2f}"
    if "order_id" in data:
        return f"order {data['order_id']} found ({data.get('status', 'status unknown')})"
    return _short(result)


def _tool_call(event: dict) -> str:
    args = ", ".join(f"{key}={_short(value, 40)}" for key, value in event.get("args", {}).items())
    outcome = "error: " if event.get("is_error") else ""
    return f"{event['name']}({args}) → {outcome}{_result(event.get('result', ''))}"


def _end_state(end: dict) -> str:
    refunds = ", ".join(
        f"£{r['amount_gbp']:.2f} on {r['order_id']}" for r in end.get("refunds", [])
    )
    hand_offs = ", ".join(h["reason"] for h in end.get("hand_offs", []))
    return f"refunds: {refunds or 'none'} · hand-offs: {hand_offs or 'none'}"


def format_trace(trace: dict, number: int, total: int) -> str:
    """Turn one saved conversation into readable lines."""
    # Recorded runs name their conversations (c062, or a case and trial), so show the name
    # too: it's what notes and lessons use to point at one conversation.
    if "conversation" in trace:
        name = f" ({trace['conversation']})"
    elif "case" in trace:
        name = f" ({trace['case']} trial {trace.get('trial', '?')})"
    else:
        name = ""
    header = (
        f"── conversation {number} of {total}{name} · {trace['backend']} {trace['model']}"
        f" · prompt {trace['prompt_version']} ──"
    )
    lines = [header]
    for event in trace["events"]:
        kind = event["type"]
        if kind == "customer":
            lines.append(_line("customer", event["text"]))
        elif kind == "retrieval":
            found = ", ".join(a["id"] for a in event["articles"]) or "none found"
            lines.append(_line("articles", found))
        elif kind == "tool_call":
            lines.append(_line("tool call", _tool_call(event)))
        elif kind == "parcel":
            lines.append(_line("parcel", event["text"].strip() or "(empty reply)"))
    lines.append(_line("end state", _end_state(trace.get("end_state", {}))))
    return "\n".join(lines)


def show(paths: list[str]) -> str:
    """Every conversation in the given trace files, numbered across all of them."""
    traces = []
    for path in paths:
        for row in Path(path).read_text().splitlines():
            if row.strip():
                traces.append(json.loads(row))
    total = len(traces)
    return "\n\n".join(format_trace(t, i, total) for i, t in enumerate(traces, start=1))
