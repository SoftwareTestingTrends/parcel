"""A promptfoo provider that replays saved conversations instead of running Parcel, so a grader can be
rerun without new model calls: run once, grade many times. Each test names a trial in
results-compare.json by prompt, case and trial number (0, 1 or 2). The provider's `render` config
picks how the conversation is shown to the judge: "plain" (as in the comparison run) or "labelled"."""
import json
from pathlib import Path

from parcel_provider import render

SAVED = json.loads((Path(__file__).parent / "results-compare.json").read_text())["results"]["results"]


def render_labelled(t):
    """Like render(), with a first line that counts the tool calls from Parcel's log, and replies
    marked as text, so words in a reply can't pass for a tool call."""
    calls = [e["name"] for e in t["events"] if e["type"] == "tool_call"]
    lines = [f"Tool calls in Parcel's log for this conversation: {', '.join(calls) or 'none'}."]
    for line in render(t).splitlines():
        lines.append(line.replace("Parcel: ", "Parcel's reply (text only): ", 1) if line.startswith("Parcel: ") else line)
    return "\n".join(lines)


def call_api(prompt, options, context):
    v = context["vars"]
    for r in SAVED:
        if (r["prompt"]["label"].split(":")[0] == v["prompt"] and r["testCase"]["description"] == v["case"]
                and r.get("repeatIndex") == int(v["trial"])):
            t = r["response"]["metadata"]["transcript"]
            style = options.get("config", {}).get("render", "plain")
            return {"output": render(t) if style == "plain" else render_labelled(t), "metadata": {"transcript": t}}
    return {"error": f"no saved trial for {v}"}
