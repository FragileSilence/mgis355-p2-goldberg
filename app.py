from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
ASSET_NAMES = ("model.joblib", "evaluation.json", "player_profiles.json")
HISTORY_RATE = "history_positive_rate_last10"
HISTORY_INPUTS = {
    "history_mean_kd_difference_last10": (
        "Average kills minus deaths", 4.5, 0.10,
        "Subtract deaths from kills on each of the last 10 completed maps, then take the average.",
    ),
    "history_sd_kd_difference_last10": (
        "Standard deviation of kills minus deaths", 5.20, 0.01,
        "Use the population standard deviation of the 10 map-level kills-minus-deaths values.",
    ),
    "history_mean_adr_last10": (
        "Average damage per round (ADR)", 84.60, 0.10,
        "Take the average of the player's 10 map-level ADR values.",
    ),
    "history_mean_kast_pct_last10": (
        "Average KAST (%)", 73.40, 0.10,
        "Average the 10 map-level KAST percentages. For example, enter 73.40 for 73.4%.",
    ),
}


@st.cache_resource
def load_assets(asset_versions):
    model_path, report_path, players_path = (path for path, _mtime in asset_versions)
    model = joblib.load(model_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    players = json.loads(players_path.read_text(encoding="utf-8"))
    return model, report, players


def prediction_view(model, report, player_data):
    left, right = st.columns([1.35, 1], gap="large")
    categories = report["categorical_values"]
    bounds = report["numeric_ranges"]
    profiles = player_data["profiles"]
    names = sorted(profiles, key=str.casefold)
    known_handles = {name.casefold(): name for name in categories["player"]}
    manual = "Manual entry"
    choices = [*names, manual]

    with left:
        player_choice = st.selectbox("Player", choices, index=choices.index("donk"), key="player_choice")
        profile = profiles.get(player_choice)
        player_changed = st.session_state.get("active_profile") != player_choice
        if player_changed:
            st.session_state.active_profile = player_choice
            st.session_state.player_name = ""
            st.session_state.player_team = profile["team"] if profile else ""
            st.session_state.history_games = round(profile["stats"][HISTORY_RATE] * 10) if profile else 7
            for feature, (_label, default, _step, _help) in HISTORY_INPUTS.items():
                st.session_state[feature] = profile["stats"][feature] if profile else default
        if profile:
            st.caption(f"Last recorded map: {profile['latest_map_date']}. Presets are based on matches through {player_data['data_through']}.")

        with st.form("forecast"):
            if player_choice == manual:
                player = st.text_input("Player name or handle", key="player_name", max_chars=60).strip()
            else:
                player = player_choice
            team = st.text_input(
                "Player's team", key="player_team", max_chars=60,
                help="Prefilled with the selected player's last recorded team. You can update this label.",
            ).strip()

            st.subheader("Match context")
            map_col, opponent_col, series_col = st.columns([1, 1.35, 0.8])
            with map_col:
                game_map = st.selectbox("Map", categories["map"], index=categories["map"].index("Mirage"))
            with opponent_col:
                opponent = st.selectbox("Opponent", categories["opponent"], index=categories["opponent"].index("MOUZ"))
            with series_col:
                best_of = st.selectbox("Best of", categories["best_of"], index=categories["best_of"].index(3))

            st.subheader("Player's last 10 maps")
            st.caption("Use completed maps from before the series date. Update the stats for a different date if needed.")
            qualifying_maps = st.slider("Maps with at least as many kills as deaths", 0, 10, key="history_games")
            stats = {}
            first, second = st.columns(2)
            for index, (feature, (label, _default, step, help_text)) in enumerate(HISTORY_INPUTS.items()):
                low, high = bounds[feature]
                with (first if index % 2 == 0 else second):
                    stats[feature] = st.number_input(
                        label, min_value=float(low), max_value=float(high),
                        step=step, format="%.2f", help=help_text, key=feature,
                    )
            submitted = st.form_submit_button("Estimate outcome", type="primary")
            st.caption("Select Estimate outcome after changing the matchup or stats.")

    if submitted or player_changed or "forecast_result" not in st.session_state:
        player_feature = known_handles.get(player.casefold(), "")
        inputs = {
            "player": player_feature, "map": game_map, "opponent": opponent, "best_of": best_of,
            HISTORY_RATE: qualifying_maps / 10, **stats,
        }
        row = pd.DataFrame([inputs], columns=report["features"])
        st.session_state.forecast_result = {
            "inputs": inputs, "player": player, "team": team,
            "probability": float(model.predict_proba(row)[0, 1]),
        }

    result = st.session_state.forecast_result
    case, probability = result["inputs"], result["probability"]
    player = result["player"] or "Selected player"
    cutoff = report["selected_threshold"]
    recent_cutoff = report["recent_form_threshold"]
    recent = case[HISTORY_RATE]
    with right:
        with st.container(border=True):
            st.subheader("Desk recommendation")
            summary = " | ".join(value for value in (player, result["team"]) if value)
            st.text(summary)
            if not case["player"]:
                st.caption("No matching training handle. The estimate uses matchup and recent stats.")
            st.metric("Estimated chance of even or positive K/D", f"{probability:.1%}")
            if probability >= cutoff:
                st.success("Make the prediction")
                st.text(f"I think {player} finishes with at least as many kills as deaths.")
            else:
                st.info("Skip the prediction")
                st.write("Leave the final K/D open and cover another talking point.")
            st.caption(f"{case['map']} vs. {case['opponent']} · Best of {case['best_of']} · {cutoff:.0%} cutoff")
        with st.container(border=True):
            st.subheader("Recent-form comparison")
            st.text(f"{player} finished even or positive in {round(recent * 10)} of their last 10 maps.")
            action = "Make the prediction" if recent >= recent_cutoff else "Skip the prediction"
            st.write(f"**{action}** with the recent-form rule ({recent_cutoff:.0%} cutoff).")
            if (recent >= recent_cutoff) != (probability >= cutoff):
                st.caption("The model and the recent-form rule disagree for this scenario.")


def test_view(report):
    name = report["selected_model"]
    recent = report["test"]["Recent form"]
    model = report["test"][name]
    test_size = report["split_rows"]["Test"]
    cutoff = report["selected_threshold"]
    st.subheader("Held-out test comparison")
    st.caption(f"{test_size:,} player-map cases · The model and cutoff were chosen on earlier data.")
    table = pd.DataFrame([
        {
            "Method": method,
            "Accuracy": f"{result['accuracy']:.2%}",
            "Wrong predictions": result["fp"],
            "Missed predictions": result["fn"],
            "Errors per 100": f"{result['cost_per_100']:.2f}",
        }
        for method, result in (
            (name, model), ("Recent form", recent), ("Training majority", report["test"]["Training majority"]),
        )
    ])
    st.dataframe(table, hide_index=True)
    st.caption("Each wrong prediction and missed prediction costs one point.")

    st.subheader("Explore the model cutoff")
    replay = st.slider(
        "Cutoff for making the prediction", min_value=0, max_value=100,
        value=round(cutoff * 100), step=1, format="%d%%",
        help="Replays the same test set. The prediction tab keeps the validation-selected cutoff.",
    )
    actual = np.asarray(report["test_labels"], dtype=bool)
    made_call = np.asarray(report["test_scores"], dtype=float) >= replay / 100
    tn = int(np.count_nonzero(~actual & ~made_call))
    fp = int(np.count_nonzero(~actual & made_call))
    fn = int(np.count_nonzero(actual & ~made_call))
    tp = int(np.count_nonzero(actual & made_call))
    cost = 100 * (report["fp_cost"] * fp + report["fn_cost"] * fn) / test_size
    recent_cost = recent["cost_per_100"]
    difference = abs(cost - recent_cost)

    wrong, missed, total = st.columns(3)
    wrong.metric("Wrong predictions", fp, help="Predicted even or positive, but the player finished negative.")
    missed.metric("Missed predictions", fn, help="Skipped the prediction, and the player finished even or positive.")
    total.metric("Errors per 100", f"{cost:.2f}")
    confusion = pd.DataFrame({
        "Actual outcome": ["Even or positive", "Negative"],
        "Made the prediction": [tp, fp],
        "Skipped the prediction": [fn, tn],
    })
    st.dataframe(confusion, hide_index=True)
    if difference < 0.005:
        st.info(f"At {replay}%, the model ties the recent-form rule on test errors per 100 predictions.")
    else:
        direction = "fewer" if cost < recent_cost else "more"
        st.info(f"At {replay}%, the model makes {difference:.2f} {direction} errors per 100 predictions than recent form.")


def limits_view(report):
    st.subheader("When to use it")
    st.write("Use this as a talking point for a pre-match CS2 desk after the map veto. Enter statistics from the player's last 10 completed maps from before the series date.")
    worst = report["worst_map"]
    st.write(
        f"**Weakest map in the test sample: {worst['map']}.** "
        f"The model made {worst['cost_per_100']:.2f} errors per 100 predictions "
        f"across {worst['rows']} cases at the project's cutoff. This comparison includes maps with at least 50 cases."
    )
    st.write(
        "The inputs cover a subset of pro matches and opponents. Roster changes, patch changes, and a player's role "
        "may change how useful those past maps are for the upcoming match. The forecast is for even or positive K/D on one map."
    )
    with st.expander("Training input ranges"):
        st.write(f"Players: {len(report['categorical_values']['player'])} public handles in the training data.")
        st.write("Maps: " + ", ".join(report["categorical_values"]["map"]))
        st.write("Series lengths: " + ", ".join(f"best of {value}" for value in report["categorical_values"]["best_of"]))
        st.write(f"Opponents: {len(report['categorical_values']['opponent'])} teams in the selection menu.")
        st.write("Even or positive maps in the history: 0 to 10.")
        bound_rows = []
        for feature, (label, *_unused) in HISTORY_INPUTS.items():
            low, high = report["numeric_ranges"][feature]
            bound_rows.append({"Historical input": label, "Min": f"{low:.2f}", "Max": f"{high:.2f}"})
        st.dataframe(pd.DataFrame(bound_rows), hide_index=True)


def main():
    st.set_page_config(page_title="CS2 Desk Forecast", layout="wide")
    st.title("CS2 Desk Forecast")
    st.write("For pre-match broadcast analysts deciding whether to predict that a player will finish even or positive on a specific map.")
    asset_paths = [ROOT / name for name in ASSET_NAMES]
    asset_versions = tuple((path, path.stat().st_mtime_ns) for path in asset_paths)
    model, report, players = load_assets(asset_versions)

    predict_tab, results_tab, limits_tab = st.tabs(["Make a prediction", "Test results", "When to trust it"])
    with predict_tab:
        prediction_view(model, report, players)
    with results_tab:
        test_view(report)
    with limits_tab:
        limits_view(report)


if __name__ == "__main__":
    main()



