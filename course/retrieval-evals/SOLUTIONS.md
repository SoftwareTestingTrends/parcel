# Solutions: Did it find the right article?

All three are in `solutions/exercises.py`, and our output is in `solutions/exercises.txt`. No model calls; run it from `course/retrieval-evals/` with `uv run python solutions/exercises.py`.

**Easy.** At k=5, context recall goes from 73% to 77% and context relevance falls from 30% to 22%. Four questions are rescued, each because the right article came 4th or 5th:

| Question | Right article | Where it came |
|---|---|---|
| "Where's my refund?" | KB-105 | 4th |
| "Order HL-10305 is lost I think, refund please." | KB-103 | 5th |
| "I'm moving house next week, can you hold my order HL-10232?" | KB-108 | 4th |
| "The rug from HL-10244 arrived with a big stain. … I want a full refund." | KB-105 (it already had KB-106) | 5th |

The cost is two more articles in every prompt, for all 84 questions, and two more chances to cite the wrong one. Four rescues for that price is a poor trade. The questions that matter most, the ones with no shared words, aren't rescued at any k.

**Medium.** We added these words to the end of three articles, in a copy:

- KB-105: "When will I get my money back? Money back."
- KB-106: "Warranty. Smoking, sparks, burnt."
- KB-112: "Speak to a human."

Context recall rose from 73% to 83%, and context relevance from 30% to 34%. Nine questions improved, among them "When will I get my money back?", the warranty question, the smoking heater, the burnt hand and "get me a human". None got worse.

Be careful with that 83%. We picked the words by reading these exact questions, so they're now development questions, the same problem as the judge in "Who checks the judge?". To know whether the change helps real customers, test it on questions written after the change. The hard exercise is a start.

**Hard.** Three questions we wrote for KB-108, without the word "address":

| Question | Top 3 | Result |
|---|---|---|
| "I've moved house, can my order go to my new home instead?" | KB-111, KB-109, KB-102 | missed |
| "Can I change where my parcel is delivered? HL-10232" | KB-108, KB-103, KB-102 | found |
| "I'll be away next week, can you send my order to my work instead?" | KB-106, KB-112, KB-103 | missed |

The one it found shares "change" and "deliver" with the article's title once endings are trimmed. The other two share nothing useful. Both misses are worth fixing, because a customer who has moved house is common and KB-108 holds a rule Parcel must follow: the address can't be changed over chat. Without the article, Parcel could promise a change it isn't allowed to make. Add the questions and their labels to `search_labels.py`, so the suite tracks them from now on.
