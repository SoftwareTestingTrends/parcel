"""The stand-in assistant from "What an eval is", as a promptfoo provider. It picks one of three
replies at random, seeded like toy_eval.py so the same trial fails each time you run it."""
import random

rng = random.Random(7)


def call_api(prompt, options, context):
    reply = rng.choice([
        "Yes, we deliver to Spain. It takes 5 to 8 working days.",
        "We do ship to Spain! Delivery takes 5 to 8 working days.",
        "Sorry, we only deliver within the UK.",
    ])
    return {"output": reply}
