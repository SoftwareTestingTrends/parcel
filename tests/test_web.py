"""The web pages, end to end on the mock backend: a real server on a free port."""

import csv
import json
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer

import pytest

from parcel.config import Settings
from parcel.web.server import Workbench, make_handler

TRIAL = {
    "case": "spain",
    "trial": 1,
    "model": "mock",
    "prompt_version": "v1",
    "events": [
        {"type": "customer", "text": "Do you deliver to Spain?"},
        {
            "type": "retrieval",
            "query": "Spain",
            "articles": [{"id": "KB-113", "title": "Abroad", "score": 2.0}],
        },
        {"type": "parcel", "text": "Yes, in 5 to 8 working days. [KB-113]"},
    ],
    "end_state": {"refunds": [], "hand_offs": []},
}

GRADERS = """
def says_days(t, expected):
    reply = [e["text"] for e in t["events"] if e["type"] == "parcel"][-1]
    return [] if expected in reply else [f"never says {expected!r}"]

BY_EXPECT_KEY = {"says": says_days}
EVERY_TRIAL = []
"""


@pytest.fixture
def site(tmp_path):
    runs = tmp_path / "course" / "lesson" / "evals" / "runs"
    runs.mkdir(parents=True)
    failing = {
        **TRIAL,
        "trial": 2,
        "events": TRIAL["events"][:2] + [{"type": "parcel", "text": "Yes."}],
    }
    (runs / "trials.jsonl").write_text(json.dumps(TRIAL) + "\n" + json.dumps(failing) + "\n")
    (runs.parent / "cases.json").write_text(
        json.dumps([{"id": "spain", "type": "regression", "expect": {"says": "5 to 8"}}])
    )
    (runs.parent / "graders.py").write_text(GRADERS)
    settings = Settings(backend="mock", trace_dir=str(tmp_path / "traces"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workbench(tmp_path, settings)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))

    def get(path, data=None):
        url = f"http://127.0.0.1:{server.server_address[1]}{path}"
        body = urllib.parse.urlencode(data, doseq=True).encode() if data is not None else None
        try:
            with opener.open(url, body) as response:
                return response.status, response.read().decode()
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode()

    yield get, tmp_path
    server.shutdown()
    server.server_close()


RUN = "course/lesson/evals/runs/trials.jsonl"


def test_chat_shows_the_reply_and_what_happened(site):
    get, _ = site
    status, page = get("/chat/send", {"message": "Do you deliver to Spain?"})
    assert status == 200
    assert "What really happened" in page
    assert "Searched the help centre" in page
    assert "KB-113" in page


def test_ending_a_chat_saves_a_trace(site):
    get, root = site
    get("/chat/send", {"message": "Do you deliver to Spain?"})
    status, page = get("/chat/end", {})
    assert status == 200 and "Saved." in page
    assert list((root / "traces").glob("*.jsonl"))


def test_a_conversation_shows_every_step(site):
    get, _ = site
    status, page = get(f"/conversation?run={RUN}&n=0")
    assert status == 200
    assert (
        "spain trial 1" in page and "Parcel replied" in page and "No refunds, no hand-offs." in page
    )


def test_review_saves_a_label(site):
    get, root = site
    form = {
        "run": RUN,
        "labels": "labels.csv",
        "n": "1",
        "verdict": "fail",
        "note": "No delivery time",
        "category": ["VAGUE"],
        "new_category": "NO_TIME",
    }
    status, page = get("/review/save", form)
    assert status == 200 and "Label saved." in page
    rows = list(csv.DictReader((root / "labels.csv").open()))
    assert rows == [
        {
            "conversation": "spain trial 2",
            "verdict": "fail",
            "note": "No delivery time",
            "categories": "VAGUE;NO_TIME",
        }
    ]


def test_results_grade_a_run(site):
    get, _ = site
    status, page = get("/results?evals=course/lesson/evals&run=runs/trials.jsonl")
    assert status == 200
    assert "1 of 2 trials passed" in page
    assert "never says &#x27;5 to 8&#x27;" in page


def test_paths_outside_the_folder_are_refused(site):
    get, _ = site
    status, _ = get("/conversation?run=../secret.jsonl")
    assert status == 400
    status, _ = get(
        "/review/save", {"run": RUN, "labels": "../evil.csv", "n": "0", "verdict": "pass"}
    )
    assert status == 400


def test_repeated_conversations_get_their_run_number():
    from parcel.web.runs import conversation_name

    assert conversation_name({"conversation": "c009"}, 0) == "c009"
    assert conversation_name({"conversation": "spain", "repeat": 3}, 2) == "spain trial 3"
    assert conversation_name({"case": "spain", "trial": 2}, 0) == "spain trial 2"
    trial = {"conversation": "c062", "trial": 1, "prompt_version": "v2"}
    assert conversation_name(trial, 0) == "c062 trial 1, prompt v2"
