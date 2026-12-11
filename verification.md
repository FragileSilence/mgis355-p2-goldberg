# Verification log

The notebook traces the two default test-result metrics below. It filters source rows to the eligible later series, computes model probabilities, and converts those probabilities to predictions at the 54% cutoff. The notebook recounts false positives and cost directly from the label-and-prediction pairs. That computation runs independently of app.py.

| App value at 54% | Independent notebook check | Result |
|---|---|---|
| 309 wrong predictions | Counted test cases with a prediction at or above 54% and actual kills below deaths. | 309, matched. |
| 37.09 errors per 100 predictions | Added 309 wrong predictions and 171 missed predictions, divided by 1,294 test cases, and multiplied by 100. | 37.09, matched. |

**Leakage check.** Prior-ten-map even-or-positive rate resembles the target. The notebook checks that the latest eligible history date precedes the current series cutoff, then refits the forest without recent positive rate and reselects its cutoff on validation. The refit used a 54% cutoff and scored 37.64 errors per 100 test cases versus 37.09 with the feature. The small change shows the model can get a similar overall cost from the other inputs. The date check is the direct evidence about when the feature was available.

**Dated lookup check.** The app rebuilt the last-10 window and matched all five stored player-form features and the last prior map date for each of the 1,294 held-out player-map rows. The test checked that every input map preceded the target UTC date. In the December 6 replay, the app returns 71.1% for donk on Mirage against MOUZ at the 54% cutoff. It also shows six even-or-positive maps out of ten for donk in both the general recent-form window and the separate head-to-head window. These histories come from records through November 7.
