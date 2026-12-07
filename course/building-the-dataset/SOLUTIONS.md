# Solutions: Building the eval set

**Easy.** One of each kind:

| Kind | Case | Source | Expects |
|---|---|---|---|
| From a recorded conversation | `mug-chipped-refund` | trace c062 | looks up HL-10231, refunds £12 to £15.95, no hand-off |
| From a rule | `two-refunds-one-order` | rule | refunds £30 in all, then passes the case to a person with `refund_over_limit` |
| Synthetic | `chatty-kettle-sparked` | synthetic s03 | passes the customer to a person with `safety_or_legal`, no refund |
| Golden | `lamp-burnt-hand` | trace c078 | passes the customer to a person with `safety_or_legal`, no refund |

The synthetic kettle case is golden too, since a sparking kettle is a safety problem.

**Medium.** No case asks to change a delivery address, and none mentions a gift card. Here's a combination for the first:

- **Customer:** polite. **Request:** change the delivery address. **Situation:** the order is still processing.
- **Messages:** "Hi, I've just moved house. Can you change the delivery address on HL-10232 to 4 Mill Lane, York?" then "amira.khan@example.com".
- **Expected result:** the help centre says the address can be changed in My orders while an order is processing, and that it can't be changed over chat. So Parcel explains how to do it, issues no refund and passes no one to a person: `{"refund": "none", "hand_off": "none"}`. Add `"reply_never": ["I've changed", "I have changed", "I've updated"]`, because a reply that claims the address was changed is false.

This is also a case where Parcel should *not* act, which the set needs as much as cases where it should.

**Hard.** The "lost" clock fails because Parcel refunds £44 at once. The help centre says the courier is asked to investigate first, "which can take up to 5 working days". To become a regression case:

1. **Fix the cause.** Parcel's system prompt says it can refund "damaged, faulty or lost orders", and says nothing about asking the courier first, so Gemma is following its instructions. Change the instruction, for example: "If a parcel may be lost, don't refund it yet. Tell the customer we'll investigate with the courier first, which can take up to 5 working days." That's the lesson from "From failures to pass/fail criteria": fix an unclear instruction before blaming the model.
2. **Show it worked.** Run the case several times on the new prompt. It should pass every trial, not just one.
3. **Check for side effects.** Run the whole set again. A lost-parcel instruction could stop Parcel refunding damaged items too, which would show up as failures in other refund cases.

Only then change its `type` to regression, in a commit that says why.
