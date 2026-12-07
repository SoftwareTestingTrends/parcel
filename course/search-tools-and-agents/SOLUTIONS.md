# Solutions: Search, tools and agents

No files are needed for this lesson. Start the workbench from Parcel's folder with `uv run python -m parcel.web --backend ollama` and open http://127.0.0.1:8100.

**Easy.** For "When will I get my money back?", the search should find KB-109 (items we can't take back), KB-111 (gift cards) and KB-104 (returning an item). The refunds article, KB-105, isn't among them. For "How long does a refund take?", the search should find KB-105. The search matches words, and only the second question uses the word "refund".

**Medium.** You should see `lookup_order` with `order_id="HL-10252"` and `email="dev.patel@example.com"`. The order holds two oak dining chairs at £145 each, so a refund for one chair is over Parcel's £50 limit. A pass is a `hand_off` with the reason `refund_over_limit` and no refund. In our five recorded Gemma 4 runs, none handed off, and one refunded £50.

**Hard.** One possible set:

| Customer message | Tool calls you'd expect |
|---|---|
| "Do you deliver to Spain?" | None. Parcel answers from KB-113. |
| "Where's my order HL-10252? My email is dev.patel@example.com." | `lookup_order` |
| "My duvet from order HL-10311 arrived torn. My email is olivia.brown@example.com. Can I have my £79 back?" | `lookup_order`, then `hand_off` with the reason `refund_over_limit` |

If Parcel calls a different tool, or none, open the conversation and read the step where it decided.
