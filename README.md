# Singapore Major Desk Forecast

A Streamlit tool for CS2 broadcast analysts to decide whether to predict that a player finishes a selected map with at least as many kills as deaths.

- [Live Streamlit app](https://mgis355-p2-goldberg-p9sv4zqcbxfxk7ftm7qqms.streamlit.app/)
- [GitHub repository](https://github.com/FragileSilence/mgis355-p2-goldberg)
- Defense video link to be added after recording.

## Demo

Open **Make a prediction**. The defaults recreate donk on Mirage against MOUZ in the December 6, 2026 Stage 3 best-of-three. The app uses records before the selected UTC day. It shows the player's recent form, the opponent's independently counted team-map form, and the player's head-to-head record. Expand **Actual result** after showing the model output. The source ends November 7, so the example uses pre-Major form. [HLTV match results](https://www.hltv.org/matches/2400788/mouz-vs-spirit-pgl-major-singapore-2026)

A probability of 54% or higher suggests making the on-air prediction. Opponent recent team form and head-to-head provide context. The forest uses the opponent name, map, series format, player handle, and the player's five recent-form statistics. **Test results** compares the model and the recent-form baseline on 1,294 held-out player-map rows and lets you replay the threshold. **When to trust it** describes coverage, input limits, and the weakest map in the test.

## Reproduce locally

Use Python 3.12. From the project directory:

~~~shell
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

Run model.ipynb top to bottom using the packages in requirements-model.txt to regenerate model.joblib and evaluation.json from data/cs2_player_maps.csv. The app reads the saved outputs and the included player_profiles.json. The dated lookup can be regenerated with python build_history.py <original-kaggle-archive.zip>.

