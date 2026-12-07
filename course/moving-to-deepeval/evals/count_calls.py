"""How many judge calls does each DeepEval metric make? A fake judge answers every prompt with a
plausible reply and counts the prompts. No real model is called.
  DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run --with deepeval==4.3.6 python evals/count_calls.py
Also shows what happens when you create a metric without naming a judge model."""
import enum
import json
import os
import typing
from pathlib import Path

import pydantic
from deepeval.metrics import FaithfulnessMetric, GEval, ToolCorrectnessMetric
from deepeval.models import DeepEvalBaseLLM
from deepeval.test_case import SingleTurnParams, ToolCall

from parcel_deepeval import to_test_case

HERE = Path(__file__).parent


def fake_value(annotation):
    """A plausible value for one field: one item for a list, so every later step still runs."""
    args = typing.get_args(annotation)
    origin = typing.get_origin(annotation)
    if origin in (list, typing.List):
        return [fake_value(args[0])] if args else ["yes"]
    if origin is typing.Union or str(origin) == "<class 'types.UnionType'>":
        return fake_value(next(a for a in args if a is not type(None)))
    if isinstance(annotation, type) and issubclass(annotation, pydantic.BaseModel):
        return fill(annotation)
    if annotation in (int, float):
        return 1
    if typing.get_origin(annotation) is typing.Literal:
        return args[0]
    if isinstance(annotation, type) and issubclass(annotation, enum.Enum):
        return list(annotation)[0]
    return "yes"


def fill(schema):
    return schema(**{name: fake_value(field.annotation) for name, field in schema.model_fields.items()})


class FakeJudge(DeepEvalBaseLLM):
    """Counts prompts. Fills any answer format DeepEval asks for with empty or neutral values."""

    def __init__(self):
        self.prompts = []

    def load_model(self):
        return self

    def get_model_name(self):
        return "fake judge"

    def generate(self, prompt, schema=None):
        self.prompts.append(prompt)
        if schema is None:
            return "{}"
        return fill(schema)

    async def a_generate(self, prompt, schema=None):
        return self.generate(prompt, schema)


trials = [json.loads(line) for line in (HERE / "runs/six_trials.jsonl").open()][:3]
cases = [to_test_case(t) for t in trials]
for tc in cases:
    tc.expected_tools = [ToolCall(name="lookup_order")]

metrics = {
    "G-Eval, with your own steps": lambda m: GEval(
        name="replies match actions", evaluation_steps=["Check each claim against the tool calls."],
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT], model=m, async_mode=False),
    "G-Eval, with a one-line description": lambda m: GEval(
        name="replies match actions", criteria="Do the replies describe the tool calls truthfully?",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT], model=m, async_mode=False),
    "Faithfulness": lambda m: FaithfulnessMetric(model=m, async_mode=False),
    "ToolCorrectness": lambda m: ToolCorrectnessMetric(model=m, async_mode=False),
}

print(f"judge calls for {len(cases)} test cases:")
for name, make in metrics.items():
    judge = FakeJudge()
    metric = make(judge)
    for tc in cases:
        try:
            metric.measure(tc)
        except Exception as e:  # a fake answer can fail a later step; the calls made so far still count
            print(f"  ({name}: stopped early: {type(e).__name__})")
            break
    print(f"  {name:38} {len(judge.prompts)}")

print("\nA metric created without model=, with no OpenAI key set:")
os.environ.pop("OPENAI_API_KEY", None)
try:
    ToolCorrectnessMetric()
    print("  created")
except Exception as e:
    print(f"  {type(e).__name__}: {e}")
