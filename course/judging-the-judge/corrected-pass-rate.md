# Correcting the pass rate a judge reports

`evals/check_judge.py` prints a third line: the pass rate the judge reported, and a corrected one. This note explains the correction. The lesson "Who checks the judge?" leaves it here because you only need it once you run a judge on more conversations than you can label.

## The idea

When a judge grades thousands of conversations, you can't label them all. But if you've measured how often it catches a real failure (the catch rate, or TPR) and how often it passes a real pass (the true-negative rate, TNR), you can estimate the fail rate a perfect judge would have reported. The formula comes from medical testing, where a test with known error rates is used to estimate how common a condition really is (Rogan and Gladen, 1978):

```python
def corrected_fail_rate(judge_fail_rate, tpr, tnr):
    """The failure rate you'd see with a perfect judge, from the rate this judge reports."""
    return (judge_fail_rate + tnr - 1) / (tpr + tnr - 1)
```

## On the held-out set

The judge failed 2 of 108 trials, a fail rate of 1.85%. Its catch rate was 50% (2 of 4) and its TNR was 100% (104 of 104):

```
corrected fail rate = (0.0185 + 1 - 1) / (0.5 + 1 - 1) = 0.037
```

That's 3.7%, or 4 in 108, which is what we labelled by hand. The judge reported a 98.1% pass rate; the corrected rate is 96.3%.

## Be careful with it

- The correction is only as good as the catch rate and TNR you put in. Ours rest on 4 real failures, so the corrected number is rough too.
- If `tpr + tnr - 1` is close to zero, the judge is barely better than a coin, and the correction blows up. Fix the judge instead.
- It corrects a rate, not individual verdicts. You still don't know *which* trials the judge got wrong.
