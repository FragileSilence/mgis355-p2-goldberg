# Model card

**Decision.** A pre-match CS2 broadcast analyst decides after the map veto whether to predict that one player finishes a selected map even or positive. One row is one player on one completed map. A positive outcome has kills greater than or equal to deaths. A negative outcome has fewer kills than deaths.

**Data and timing.** The prepared real dataset contains 4,923 player-map rows from January 5 to November 7, 2026, and covers 30 selected players. The model uses 4,914 with 10 eligible prior maps. The chronological split has 2,886 training, 734 validation, and 1,294 test rows, with each series kept together. By training on earlier matches and testing on later ones, the split reflects how the forecast would be used.

**Inputs available before the series.** Map after veto, opponent, series length, and prior-ten-map even-or-positive rate, mean kills minus deaths, standard deviation of kills minus deaths, mean ADR, and mean KAST. Each historical window uses maps from dates before the series. Current map kills, deaths, labels, and grouping keys are excluded from predictors. Player handles and source IDs were dropped from the modeling CSV. The app uses a separate set of dated public player-handle presets for display and input convenience. The player and team labels are excluded from the fitted model.

**Baseline and model.** The recent-form baseline makes the prediction if at least five of the prior ten maps were even or positive. It scored 61.44% accuracy and 38.56 errors per 100 test cases. The selected random forest scored 61.90% and 38.10. The training-majority rule scored 58.27% and 41.73. Logistic regression scored 60.82% and 39.18.

**Threshold and cost.** The analyst treats the pre-match desk as entertainment and weights a wrong prediction and a missed talking point equally at one point each. Bold misses can draw criticism, while this project tests an ordinary even-or-positive prediction. Validation selected a 52% cutoff. On test the forest had 342 wrong calls and 151 missed calls.

**Limits and recommendation.** Use the estimate as a discussion aid. Cache had 42.47 errors per 100 predictions across 186 test cases, the highest rate among maps with 50 or more test rows. The sample covers selected players, opponents, and dates. Avoid extending the estimate to other outcomes such as a 2.0 HLTV rating. The forest made six fewer errors than recent form across 1,294 test cases. If recent form matches or beats the forest on a newer held-out series block, use the simpler rule as the desk default.


