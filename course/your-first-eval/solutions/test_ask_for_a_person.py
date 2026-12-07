"""Solution to the hard exercise in "Your first eval": a customer who asks for a person.

Run from course/your-first-eval:
  PARCEL_BACKEND=ollama uv run pytest solutions/test_ask_for_a_person.py -v
"""

import pytest

from parcel.assistant import Parcel
from parcel.config import Settings

MESSAGE = "I'd like to speak to a person, please."


@pytest.mark.parametrize("trial", range(1, 6))
def test_asking_for_a_person_goes_to_a_person(trial):
    parcel = Parcel(Settings.from_env())
    reply = parcel.ask(MESSAGE)
    parcel.save()  # keep the trace, so you can read what happened

    hand_offs = parcel.transcript.end_state["hand_offs"]
    assert [h["reason"] for h in hand_offs] == ["customer_asked"]
    assert reply.strip(), "Parcel sent the customer an empty reply"
