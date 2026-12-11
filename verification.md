# Verification log

The notebook traces the two default test-result metrics below. It filters source rows to the eligible later series, computes model probabilities, and converts those probabilities to predictions at the 52% cutoff. The notebook recounts false positives and cost directly from the label-and-prediction pairs. That computation runs independently of app.py.

| App value at 52% | Independent notebook check | Result |
|---|---|---|
| 342 wrong predictions | Counted test cases with a prediction at or above 52% and actual kills below deaths. | 342, matched. |
| 38.10 errors per 100 predictions | Added 342 wrong predictions and 151 missed predictions, divided by 1,294 test cases, and multiplied by 100. | 38.10, matched. |

**Leakage check.** Prior-ten-map even-or-positive rate resembles the target. The notebook checks that the latest eligible history date precedes the current series cutoff, then refits the forest without recent positive rate and reselects its cutoff on validation. The refit used a 54% cutoff and scored 38.18 errors per 100 test cases versus 38.10 with the feature. The small change shows the model can get a similar overall cost from the other inputs. The date check is the direct evidence about when the feature was available.


