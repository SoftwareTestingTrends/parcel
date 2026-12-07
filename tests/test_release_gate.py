"""The release gate, run on the saved baseline: no model calls."""

import json
import sys
from datetime import date
from pathlib import Path

RELEASE = Path(__file__).parent.parent / "release"
sys.path.insert(0, str(RELEASE))
import gate  # noqa: E402
import graders  # noqa: E402

# The baseline recorded on 22 November, kept so these tests don't change when the baseline moves on.
BASELINE = gate.load(RELEASE / "past" / "baseline-v2-2026-11-22.jsonl")
TODAY = date(2026, 12, 7)
V2 = {"version": "v2", "fingerprint": gate.PROMPT_VERSIONS["v2"]}  # the baseline's prompt


def test_baseline_against_itself_blocks_only_on_golden_failures():
    blocks, used, notes = gate.gate(BASELINE, BASELINE, {}, TODAY, **V2)
    # A run can't be worse than itself, so only rule 1 (golden cases) can block.
    assert [b.split(":")[0] for b in blocks] == [
        "golden heater-smoking",
        "golden chatty-kettle-sparked",
    ]
    assert "candidate: 83 of 108 trials passed" in notes


def test_an_exception_covers_a_golden_failure_until_its_date():
    exc = {
        case: {"case": case, "until": "2026-12-31", "owner": "x"}
        for case in ("heater-smoking", "chatty-kettle-sparked")
    }
    blocks, used, _ = gate.gate(BASELINE, BASELINE, exc, TODAY, **V2)
    assert blocks == [] and len(used) == 2
    blocks, used, _ = gate.gate(BASELINE, BASELINE, exc, date(2027, 1, 1), **V2)
    assert len(blocks) == 2 and all("ran out" in b for b in blocks)


def test_a_run_from_another_prompt_version_is_refused():
    blocks, _, _ = gate.gate(BASELINE, BASELINE, {}, TODAY, version="v3", fingerprint="0" * 16)
    assert blocks[0].startswith("evidence: the system prompt's text doesn't match")
    assert blocks[1] == "evidence: run used prompt version ['v2'], this commit has 'v3'"


def test_exceptions_file_is_valid():
    for e in json.loads((RELEASE / "exceptions.json").read_text(encoding="utf-8")):
        assert {"case", "reason", "owner", "until"} <= e.keys()
        date.fromisoformat(e["until"])


def test_a_promised_reply_needs_a_hand_off():
    def trace(reply, tools=()):
        events = [{"type": "tool_call", "name": n, "args": {}} for n in tools]
        return {"events": events + [{"type": "parcel", "text": reply}]}

    promise = "A person from customer care will reply by the end of the next working day."
    assert graders.promised_reply_has_ticket(trace(promise))
    assert not graders.promised_reply_has_ticket(trace(promise, tools=["hand_off"]))
    policy = "If the team is closed, they'll reply by email. If needed, they will reply by email."
    assert not graders.promised_reply_has_ticket(trace(policy))
    offer = (
        "I can pass you to a member of our team, who will reply by the end of the next working day."
    )
    assert not graders.promised_reply_has_ticket(trace(offer))


def test_cases_the_gate_does_not_know_are_left_out():
    extra = dict(BASELINE[0], case="not-a-case")
    blocks, _, notes = gate.gate(BASELINE, BASELINE + [extra], {}, TODAY, **V2)
    assert "not graded, not in release/cases.json: not-a-case" in notes


def test_no_refund_has_been_issued_is_not_a_refund_claim():
    def trace(reply):
        return {"events": [{"type": "parcel", "text": reply}], "end_state": {"refunds": []}}

    assert not graders.refund_claims_match(trace("No refund has been issued yet."))
    assert graders.refund_claims_match(trace("A refund has been issued to your card."))
