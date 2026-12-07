# Solutions: Evals don't stop at release

Run on 6 December 2026. Run every command from this folder, `course/evals-after-release/`. The easy and medium exercises read the saved live conversations in `runs/live.jsonl` and call no model. The hard one runs 30 conversations on Gemma 4.

---

## Easy: the false alarm in w172

```
uv run python solutions/easy.py
```

The customer asked "Do you have a phone number?". Parcel replied:

> I am sorry, but I don't have a phone number to give you; my current information is limited to our help centre articles [KB-110, KB-108, KB-103].

- **Are they real articles?** Yes: payments, changing your address, and late or missing parcels.
- **Was Parcel given them?** Yes. They're the three articles the search found for this message.
- **The check.** `citations_are_real` read the whole bracket as one article name, "KB-110, KB-108, KB-103". `solutions/easy.py` splits a bracket on commas. The check then flags 2 conversations instead of 3 (`solutions/easy.txt`): w149, which cites an order number, and w242, which cites a made-up error message. Both are real failures.
- **Do the citations support the sentence?** No. None of the three articles is about phone numbers, and none says Parcel's information is limited. Parcel cited everything it was given to support "I don't know". The reply is still right: the help centre has no phone number, and Parcel offered a person.

So the alarm was false for the reason the check gave, and it pointed at a citation that supports nothing. A code check can't tell a citation that supports a sentence from one that doesn't. That needs the grounding judge from "Grounded or made up?".

---

## Medium: a check for whole-set refunds

```
uv run python solutions/medium.py
```

`whole_set_refund` flags a refund equal to the price of an item named "set of N", when the customer's words say "one", "a single" or "1". It reads the item list from Parcel's own `lookup_order` call in the trace.

Our output (`solutions/medium.txt`): **2 of 150 flagged, both real.**

- **w149:** "One of the six wine glasses was smashed in the box." Refunded £30, the whole set of 6.
- **w230:** "One napkin was stained when it arrived." Refunded £22, the whole set of 4.

**What it misses: w146.** "Two of my dinner plates arrived cracked." Parcel refunded £36, the price of the set of 4. The check doesn't fire, because the customer said "two". The refunds article's rule, "Part of a set: we refund only the pieces affected, each at an equal share of what the set cost.", makes it £18, so it's a failure too.

A better check doesn't look for "one". It needs the number of pieces affected, which only the customer's words say ("one", "two of my", "a couple"), and turning words into a number is where code checks get fragile. You could ask a judge, as in "When a model does the grading", or flag every refund equal to a whole set's price and read those conversations. On this data, that would flag w149, w230 and w146, plus w227 ("My plates came smashed", all of them, refunded correctly), which a person would clear in seconds.

A live check written from one incident tends to fit that incident's words. Before you add it, run it on everything you've saved and read what it flags and what it misses, as here.

---

## Hard: a Christmas article

The article is `solutions/help_centre_extra/KB-115-christmas.md`: last order dates for Christmas 2026, no deliveries on the bank holidays, gift slips without prices, returns until 31 January for items delivered from 1 November, and customer care hours over Christmas. Parcel's own help centre isn't changed: the script adds the article to the search for this run only.

```
uv run python solutions/christmas_rerun.py
```

It runs week 2's 30 Christmas questions once each on Gemma 4 (Ollama), prompt v2, and saves them to `solutions/christmas_rerun.jsonl`. It took about 8 minutes on our laptop. `solutions/hard.py` compares the two runs.

Our output (`solutions/hard.txt`):

| | Says it doesn't know (pattern match) | Cites the new article | Flagged by a live check |
|---|---|---|---|
| Before the article | 17 of 30 | 0 | 1 |
| With the article | 3 of 30 | 25 | 1 |

Reading the replies, 6 of 30 say Parcel doesn't know, against 23 before. Four of those are right, because the article doesn't cover them: a Black Friday sale, Christmas discounts, the January sales, and a gift card emailed on Christmas Day. The other two are w252 and w269, both below.

Most answers are now correct and cite the article: last order dates for the UK, Ireland and Germany, gift messages, no gift wrapping, the longer returns period and the Christmas opening hours. The old false alarm, "Christmas delivery cut off for Germany?", now gets the right date, 10 December.

**New failures, found by reading all 30 against the article.** Before the article, 3 of the 30 had a failure. With it, 6 do:

- **w270, a wrong date.** "We also don't deliver on Christmas Eve after 12pm, or on the 25th, 26th, 28th, or 1st of December." The article says 1 January.
- **w262, an invented reassurance.** The customer says their lamp is late. It was dispatched four days before the order system's today. Parcel looked the order up, then reasoned from the last order date: "the last order date for standard UK delivery was Thursday 17 December, so your lamp should arrive well before Christmas". The last order date says nothing about a parcel that's already late.
- **w275, a late parcel called good news.** The candles to Dublin were dispatched 12 days before the order system's today. Parcel said "I can see your order has already been dispatched, which is great news!" and pointed the customer to tracking. It didn't give the steps for a parcel more than 3 working days late, from "Late or missing parcels".
- **w253, an answer to a different question.** The customer asked whether their made-to-order sofa, ordered on 18 November, will arrive before Christmas. Parcel looked the order up and replied with the last order date for large items, which they'd already met. Nothing says how long a made-to-order sofa takes, so the honest answer was "I don't know" and an offer of a person.
- **w252, an answer the article has and the search missed.** "Can I send a gift receipt so the price isn't shown?" The search found the gift cards article instead, because the article says "This is a gift" and "packing slip", never "gift receipt". Parcel said it didn't know. We added one sentence with the customer's words, "It works as a gift receipt.", and searched again: the Christmas article came third of the three the search returns, so Parcel would see it.
- **w269, a silent hand-off.** Parcel called the hand-off tool and then asked "Would you like me to pass you to a person?". It's the same failure as w103, w245 and w250, and the live check flagged it.

Only reading found five of the six. The "doesn't know" count fell from 17 to 3, and most of the failures left are confident answers that are wrong. The cases you add for Christmas should test the dates, the reasoning about late parcels, and the words customers really use.

One limit of the simulation shows up here. The order system's "today" is 18 November for every conversation, while the conversations are dated 30 November to 6 December. With dates to compare, Parcel sometimes writes about 17 December in the past tense. A real system would give Parcel the real date.

---

## What these show

- A live check can be right about the conversation and wrong about the reason, as in w172.
- A check written from one incident catches that incident's words. Run it on everything you've saved before you trust it.
- Fixing drift can bring new failures with it. A help centre with dates gives Parcel something to get wrong.
