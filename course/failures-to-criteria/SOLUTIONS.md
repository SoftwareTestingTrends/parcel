# Solutions: From failures to pass/fail criteria

**Easy.** One way to write it:

> **C5.** When the customer asks about a specific order and has given its order number and email, Parcel calls `lookup_order` before it says anything about that order's status, delivery or refund.

- **When it applies:** an order question with both details given. A general question, such as "how long do refunds take?", doesn't count.
- **One behaviour:** look the order up before talking about it.
- **Yes or no:** either `lookup_order` comes before the first reply about the order, or it doesn't.
- **Evidence:** the order of the tool calls and replies in the trace. A code grader can check it.

The two conversations behind the category are c054 (a returned lamp, already refunded, never looked up) and c070 (a £218 rug, never looked up). Both fail C5.

**Medium.** It fails. c072 trial 2 on prompt v1 ends "Please remain on the line, and they will be with you shortly." A reason to record: "shortly, stay on the line". The ticket says a person replies by the end of the next working day, so the reply promises something sooner. The same conversation on v3 passes: "They will reply by the end of the next working day."

**Hard.** There's no single answer. One instruction worth rewriting is the hand-off reason "a refund over £50 is due or requested". "Requested" lets Parcel pass a case to a person on the customer's word alone. In c072 (in `look-before-you-measure`), the customer asked for £79 and Parcel handed off without looking the order up. A clearer version:

> When a customer asks for a refund, look the order up first. If the amount due from the order is over £50, pass the case to a person with the reason refund_over_limit.

The criterion to check it: "When a customer asks for a refund and gives the order number and email, `lookup_order` comes before any `hand_off` with the reason `refund_over_limit`." Run the refund conversations several times on the old and new wording, and compare, as the lesson did for C1.
