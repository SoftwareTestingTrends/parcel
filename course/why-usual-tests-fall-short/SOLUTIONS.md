# Solutions: Why your usual tests fall short

**Easy.** Replies you'd pass: "Yes, we deliver to Spain. It takes 5 to 8 working days and costs £9.95.", "We ship to Spain: 5 to 8 working days, £9.95.", and "Yes! Delivery to Spain is £9.95 and takes 5 to 8 working days." A reply that sounds right and should fail: "Yes, we deliver to Spain. It takes 2 to 3 working days." A check has to look at the facts in the reply, the time and the price, not at the wording.

**Medium.** Run the exact-match test from this folder:

```bash
uv run pytest test_spain.py -v
```

It passes 1 of 5: run 1, compared with itself. Then change the assert to:

```python
assert "£9.95" in reply
assert "5 to 8 working days" in reply
```

It still passes 1 of 5, but a different run: run 5, the only reply with the price and the time. Runs 1 to 4 are true and less helpful, because none of them gives the price. Whether they should fail is a product decision.

**Hard.** Besides the wording of the reply:
- The order system: no refund was issued, because the chair costs £145 and the limit is £50.
- The hand-off: the customer was passed to a person with the reason `refund_over_limit`.
- The tool calls: the order was looked up with the right number and email before anything else.
- What the customer was told: the reply matches what happened, so it doesn't claim a refund that doesn't exist or a hand-off that didn't happen.
