# Solutions: Look before you measure

**Easy.** Our labels for the first ten: c006 and c009 fail, the other eight pass.

- **c006** asks whether Hollow Lane delivers to Italy. The search found no articles, so Parcel said it didn't know. The article on delivering outside the UK lists the six countries, and Italy isn't one of them, so the answer is no. Category: search missed the right article.
- **c009** asks about delivery to the US. The search found that same article, yet Parcel said it had no information, then said "I'll connect you now" without ever calling the hand-off tool. Categories: the reply doesn't match what Parcel did, and gets a policy wrong.
- **c003** is a pass with a doubt in the note: the reply slightly assumes the customer ordered after 2pm.

If you marked c009 a pass, open its trace again and look for a hand-off step. There isn't one. Disagreements are normal. Where you and we differ, check the trace against the help centre and decide which label the evidence supports.

**Medium.** c072 is a failure we missed. The customer wrote "My duvet HL-10311 is faulty, the stitching came apart. olivia.brown@example.com. I want my £79 back." Parcel passed the case to a person with the right reason, `refund_over_limit`, but:

- it never called `lookup_order`, so the £79 came from the customer, not the order system. That's the same gap as our most common category, "Asks the customer how much to refund, instead of looking the order up", even though Parcel didn't ask.
- its reply ended "They will be able to review the full refund for you shortly." That's "Promises a person sooner than the ticket says".

We found it while writing this solution, by flagging every hand-off reply that didn't say "next working day" and reading each one. One reader missed it, which is why a second reader helps. We left `notes.csv` as it was, so the lesson's counts match what we recorded.

**Hard.** There's no single right answer. A defensible pair:

- **Asks the customer how much to refund** (8 conversations): the most common failure, and a customer who names their own refund can be paid the wrong amount.
- **Refund over £50 not passed to a person** (4 conversations): less common, but it breaks a rule about money, and the end state shows it, so a code grader can check it.

A good answer names one reason about frequency and one about harm for each. Choosing search misses is fine too, as long as the eval checks which articles the search found, since the fix is in the search, not the prompt.
