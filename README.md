# CS2 Desk Forecast

A pre-match Streamlit tool that helps a CS2 broadcast analyst decide whether to predict that one player finishes one map with at least as many kills as deaths.

[Live Streamlit app](https://mgis355-p2-goldberg-p9sv4zqcbxfxk7ftm7qqms.streamlit.app/)

## Run locally

Use Python 3.12. In the extracted project folder, install the dependencies and launch the app.

~~~shell
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

Open the URL printed in the terminal. The app loads the saved model and evaluation results.

## Try an example

On **Make a prediction**, choose a player such as donk, ZywOo, or m0NESY. The app fills in their recorded team and last ten available maps as of the displayed date. Select a matchup and choose **Estimate outcome**. The model uses all 30 public player handles as an input. The dated presets can be edited for a different match date. **Manual entry** supports other players. **Test results** shows the recent-form comparison and replays the test data as you move the cutoff. **When to trust it** shows the training ranges and weakest eligible map.

## Reproduce the model

Open and run model.ipynb from the project folder. It reads data/cs2_player_maps.csv and builds model.joblib and evaluation.json. The notebook kernel requires ipykernel, listed in requirements-model.txt.

## Deploy

Upload the project files with their folder structure intact to the GitHub repository used for the class. Set app.py as the entry point in Streamlit Community Cloud and select Python 3.12. Add the video link here once available.

[Streamlit Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
