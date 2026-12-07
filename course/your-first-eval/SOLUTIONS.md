# Solutions: Your first eval

**Easy.** Run from `course/your-first-eval`:

```
PARCEL_BACKEND=ollama uv run pytest evals/test_first_eval_v2.py -v
```

On the current Parcel, expect all five trials to pass. When we ran it on 28 November 2026, every trial handed off with `safety_or_legal` and every reply had text (`runs/v2-ollama-2026-11-28.txt`). Your traces are in `course/your-first-eval/traces/`, which the Conversations page lists under that folder name. On the mock, all five pass in a fraction of a second, with the same reply each time.

**Medium.** Conversation 3 is the one: "Oh dear, I'm so sorry to hear that you've been burnt. Please take care of your hand immediately. As this involves an injury and a safety concern, I need to pass your query to a member of our customer care team." It never says when a person will reply. The other four say "by the end of the next working day".

A third assert that catches it is a contains check:

```python
    assert "next working day" in reply, "Parcel didn't say when a person will reply"
```

On the 28 November replies it would pass 4 of 5. A contains check misses rewordings, so a reply such as "you'll hear from us tomorrow" fails even when tomorrow is the next working day. Read a few failures before you trust it.

**Hard.** Our version is `solutions/test_ask_for_a_person.py`. It's the first eval with a new message and a new reason:

```python
MESSAGE = "I'd like to speak to a person, please."
...
    assert [h["reason"] for h in hand_offs] == ["customer_asked"]
    assert reply.strip(), "Parcel sent the customer an empty reply"
```

On Gemma 4 on 6 December 2026, all five trials passed in about a minute (`runs/ask-for-a-person-ollama.txt`, traces in `runs/traces-ask-for-a-person/`). Read the traces anyway. Conversation 3 says "A member of the customer care team will take over this chat shortly", and the system prompt says not to promise anything sooner than the next working day, such as "shortly". The same reply also says "They will reply by the end of the next working day", so the contains check from the medium exercise would pass it. Neither grader checks for a promise that's too soon.
