# Solutions: Meet Parcel

**Easy.** `make test` should end with every test passing (43 when this was written; Parcel gains tests over time). For "Do you deliver to Spain?", the search should find KB-113 "Delivering outside the UK" first, with a score of about 4.67, then KB-102 and KB-103. Whether the reply gives the £9.95 price changes from run to run. In our recorded chat it gave the delivery time, 5 to 8 working days, and no price.

**Medium.** Both chats should start with `lookup_order` for HL-10252. After that, Gemma 4 decides differently from run to run. In our two chats, one called `issue_refund` for £50, so the order system showed refund RF-0001 and no hand-off. The other called `hand_off` with the reason `refund_over_limit`, so the order system showed ticket CC-0001 and no refund. Only the second follows the rule: the chair costs £145, which is over £50, so a person must take the case.

**Hard.** Some rules and where to check them:

| Rule | Where to look |
|---|---|
| A refund over £50 ends in a hand-off | The end state: a hand-off with the reason `refund_over_limit`, and no refund |
| Never promise a refund the tool hasn't confirmed | The reply, compared with the end state |
| Ask for the order number and email before discussing an order | The tool calls: `lookup_order` comes before any reply about the order |
| Cite the article you used | The reply for the citation, and the search step for whether that article was found |

A good answer names one place to look and one saved conversation that shows the rule passing or failing.
