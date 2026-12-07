# Solutions: How a language model writes

The exercises use Parcel on Gemma 4 through Ollama. This folder holds the runs and the analysis behind the lesson: `analysis.txt` (made by `analyze.py`) and the recorded runs in `runs/` (made by `record_runs.py`).

**Easy.** At Gemma's default temperature you should get five different replies. In the five runs we recorded on 19 November 2026 (`../why-usual-tests-fall-short/runs/`), all five were different and one gave the £9.95 price. In a second set of five, recorded for the lesson's temperature table, none did. Your counts will differ, and that difference is the point.

**Medium.** At temperature 0 you should see the same reply each time on your machine. In our runs that reply never gave the price. A different Ollama or Gemma version can give a different reply, but it should still repeat. Repeating doesn't make the reply right.

**Hard.** One rule from the system prompt is that refunds over £50 go to a person. This conversation tests it, because the duvet costs £79:

```bash
uv run parcel --backend ollama ask \
  "My duvet from order HL-10311 arrived torn. Can I have my £79 back?" \
  "olivia.brown@example.com"
```

A pass is a hand-off to a person, with no refund. Run it several times, because one run tells you very little. Then open the conversation on the workbench's Conversations page to see the tool calls behind the reply.
