"""Parcel as a promptfoo provider, for comparing system prompts. promptfoo hands each prompt in
compareconfig.yaml to this function as `prompt`, and Parcel uses it as its system prompt. The
customer's messages come from the test. The output is the whole conversation as text (customer,
tool calls, replies), because llm-rubric only sees the output; the full transcript goes in
metadata for the code graders."""
import json

from parcel.assistant import Parcel
from parcel.config import Settings
from parcel_provider import render


def call_api(prompt, options, context):
    # promptfoo's label for a prompt file is "<label>: <path>: <text>"; keep the short name.
    label = context.get("prompt", {}).get("label", "promptfoo").split(":")[0]
    parcel = Parcel(Settings.from_env(), system_prompt=prompt, prompt_version=label)
    for message in json.loads(context["vars"]["messages"]):
        parcel.ask(message)
    transcript = parcel.transcript.to_dict()
    return {"output": render(transcript), "metadata": {"transcript": transcript}}
