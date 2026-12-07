"""`parcel show` turns saved traces into text a person can read."""

import json

from parcel.cli import main
from parcel.show import format_trace

TRACE = {
    "backend": "ollama",
    "model": "gemma4:latest",
    "prompt_version": "v1",
    "events": [
        {"type": "customer", "text": "The lamp burnt my hand."},
        {
            "type": "retrieval",
            "query": "lamp",
            "articles": [{"id": "KB-106", "title": "x", "score": 1}],
        },
        {
            "type": "tool_call",
            "name": "hand_off",
            "args": {"reason": "safety_or_legal", "summary": "Burnt hand"},
            "result": '{"ticket_id": "CC-0001"}',
            "is_error": False,
        },
        {"type": "parcel", "text": ""},
    ],
    "end_state": {"refunds": [], "hand_offs": [{"reason": "safety_or_legal"}]},
}


def test_an_empty_reply_is_easy_to_spot():
    text = format_trace(TRACE, 1, 1)
    assert "parcel     (empty reply)" in text


def test_every_part_of_the_conversation_is_shown():
    text = format_trace(TRACE, 2, 5)
    assert "conversation 2 of 5 · ollama gemma4:latest · prompt v1" in text
    assert "customer   The lamp burnt my hand." in text
    assert "articles   KB-106" in text
    assert (
        "tool call  hand_off(reason=safety_or_legal, summary=Burnt hand) → ticket CC-0001" in text
    )
    assert "end state  refunds: none · hand-offs: safety_or_legal" in text


def test_show_reads_a_trace_file(tmp_path, capsys):
    path = tmp_path / "traces.jsonl"
    path.write_text(json.dumps(TRACE) + "\n" + json.dumps(TRACE) + "\n")
    assert main(["show", str(path)]) == 0
    out = capsys.readouterr().out
    assert "conversation 1 of 2" in out and "conversation 2 of 2" in out


def test_a_named_conversation_shows_its_name():
    text = format_trace({**TRACE, "conversation": "c062"}, 62, 100)
    assert "conversation 62 of 100 (c062) · ollama" in text
