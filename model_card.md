# Model card

**Decision and unit.** After the map veto, a Singapore Major broadcast analyst decides whether to predict that a player will finish even or positive on a known map. One observation is one player on one completed map. The binary target is 1 for kills greater than or equal to deaths and 0 for fewer kills than deaths.

**Data and timing.** The historical Kaggle snapshot contains 4,923 prepared 2026 player-map rows from 30 players. Of these, 4,914 have 10 prior maps. The split is chronological and keeps each series together. Train on January 13–July 30 (2,886 rows), choose the model and threshold on August 1–September 11 (734 rows), and test on September 17–November 7 (1,294 rows).

**Inputs and leakage.** Public player handle, map, opponent, series format, and the player's prior 10 maps summarized as even-or-positive rate, average and standard deviation of kills minus deaths, average ADR, and average KAST. These inputs are available before the series. The lookup excludes the selected UTC day and later dates. Legal names, source IDs, series keys, current-map kills and deaths, and the outcome label are excluded from model features. Team form and head-to-head appear as context.

**Baseline and results.** The recent-form rule makes the prediction if the player finished even or positive at least five times in their prior 10 maps. It scored 61.44% accuracy and 38.56 errors per 100 test cases. Logistic regression scored 62.67% and 37.33. The chosen random forest scored 62.91% and 37.09, or 19 fewer errors than recent form across 1,294 cases. The always-positive training majority rule scored 58.27%.

**Decision and cost.** A wrong on-air prediction and a missed talking point each cost one point. Validation selected a 54% cutoff. On test the forest made 309 wrong predictions and missed 171 opportunities. A higher cutoff trades fewer wrong calls for more missed opportunities.

**Limits.** Cache had the highest error rate among maps with at least 50 test cases, with 42.47 errors per 100 across 186 maps. Treat the forecast as a desk talking point for covered players and matchups. The last 10 maps can reflect a hot streak, a roster change, or an unbalanced schedule. The source ends November 7, 2026, and the Singapore example therefore uses pre-Major form. Older dates before September 16, 2026 display history only. The forecast targets individual K/D on one map. If recent form matches or beats the forest on a newer independent series block, use recent form as the desk default.

