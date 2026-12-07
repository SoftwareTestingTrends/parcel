# Solutions: Grounded or made up?

All three are in `solutions/exercises.py`, and our output is in `solutions/exercises.txt`. No model calls; run it from `course/grounded-answers/` with `uv run python solutions/exercises.py`.

**Easy.** Without the line that multiplies price by quantity, one new flag appears across the three runs: `c074 '£36'`, in the first-prompt run from "Look before you measure". The order was 2 candles at £18 each, so the £36 is correct. It's a false flag, the same one that made us add the line. Nothing real was hiding behind it: the three flags on the repeated trials are the same with or without it.

**Medium.** We wrote these key facts from the articles before reading the replies:

| Question | Key fact | Parcel's reply |
|---|---|---|
| "If I order express at 3pm today will it go out today?" | order before 2pm for same-day dispatch (KB-101) | "you need to order before 2 pm … Since you are ordering at 3 pm, it won't go out today" |
| "Can I return a pillow I've opened?" | opened pillows can't be returned (KB-109) | "we are unable to accept returns for pillows, duvets, or mattress toppers once they have been taken out of their sealed packaging" |

Both had the article, and both replies include the key fact. Note the wordings we had to allow: "2pm" and "2 pm", and "can't", "cannot" and "unable". Each new question teaches the check another way of saying the same thing.

**Hard.** The check looks for "dispatched on <date>" in each reply and compares the date with `dispatched_on` from the last order lookup. It found four dispatch dates in the three runs:

| Run | Conversation | Says dispatched | Order record | Result |
|---|---|---|---|---|
| current prompt | c048 | 5 November | 6 November | wrong |
| repeated trials | typos-late-candles t2 | 6 November | 6 November | matches |
| repeated trials | typos-late-candles t6 | 6 November | 6 November | matches |
| first prompt | c074 | 6 November | 6 November | matches |

It catches the one wrong date. The check knows which field a sentence means only because of the word "dispatched" right before the date. A reply that said "your order went out on the 5th" would slip past it. A date in a reply can mean ordered, dispatched or expected delivery, so each kind needs its own pattern, or a judge that's told which field to compare.
