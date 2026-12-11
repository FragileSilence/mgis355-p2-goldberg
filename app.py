from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from statistics import mean, pstdev

import joblib
import numpy as np
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
ASSET_NAMES = ("model.joblib", "evaluation.json", "player_profiles.json")
DEMO_DATE = date(2026, 12, 6)
FIRST_FORECAST_DATE = date(2026, 9, 16)
HISTORY_RATE = "history_positive_rate_last10"
@st.cache_resource
def load_assets(asset_versions):
    model_path, report_path, players_path = (path for path, _mtime in asset_versions)
    model = joblib.load(model_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    players = json.loads(players_path.read_text(encoding="utf-8"))
    return model, report, players


def last_maps(records, cutoff, opponent=None):
    return [
        row for row in records
        if row["date"] < cutoff and (opponent is None or row["opponent"] == opponent)
    ][-10:]


def player_form(maps):
    difference = [row["kills"] - row["deaths"] for row in maps]
    adr = [row["adr"] for row in maps if row["adr"] is not None]
    kast = [row["kast"] for row in maps if row["kast"] is not None]
    if len(maps) != 10 or not adr or not kast:
        return None
    return {
        HISTORY_RATE: sum(value >= 0 for value in difference) / 10,
        "history_mean_kd_difference_last10": round(mean(difference), 6),
        "history_sd_kd_difference_last10": round(pstdev(difference), 6),
        "history_mean_adr_last10": round(mean(adr), 6),
        "history_mean_kast_pct_last10": round(mean(kast), 6),
    }


def short_date(value):
    return date.fromisoformat(value).strftime("%b %d, %Y").replace(" 0", " ")


def prediction_view(model, report, history):
    categories = report["categorical_values"]
    form, result = st.columns([1.12, 1], gap="large")
    with form:
        st.subheader("Match setup")
        day = st.date_input(
            "Matchup date (UTC)", value=DEMO_DATE, min_value=date.fromisoformat(history["data_from"]),
            help="All form calculations use maps from dates before this day.",
        )
        player = st.selectbox("Player", categories["player"], index=categories["player"].index("donk"))
        left, right = st.columns(2)
        with left:
            opponent = st.selectbox("Opponent", categories["opponent"], index=categories["opponent"].index("MOUZ"))
        with right:
            game_map = st.selectbox("Map", categories["map"], index=categories["map"].index("Mirage"))
        best_of = st.selectbox("Series format", categories["best_of"], index=categories["best_of"].index(3),
                               format_func=lambda size: f"Best of {size}")

    cutoff = day.isoformat()
    records = history["players"][player]
    player_maps = last_maps(records, cutoff)
    team_maps = last_maps(history["teams"][opponent], cutoff)
    head_to_head = last_maps(records, cutoff, opponent=opponent)
    stats = player_form(player_maps)
    team = player_maps[-1]["team"] if player_maps else None

    with result:
        st.subheader("Desk forecast")
        if team:
            st.text(f"{player} | {team}")
        st.caption(f"{game_map} vs. {opponent} · Best of {best_of} · {short_date(cutoff)}")
        st.caption(f"Source data through {short_date(history['data_through'])}.")
        if day > date.fromisoformat(history["data_through"]):
            st.info("Using the pre-event data snapshot. This estimate uses the most recent records in the dataset.")
        if day < FIRST_FORECAST_DATE:
            st.info("Historical view. Forecasts start September 16, 2026, after model training and validation.")
        elif team == opponent:
            st.warning(f"Choose an opponent other than {team}, the player's last recorded team before this date.")
        elif len(player_maps) < 10:
            st.info(f"{player} has {len(player_maps)} recorded maps before this date. A forecast needs 10.")
        elif stats is None:
            st.info("The selected maps need recorded ADR and KAST to calculate a forecast.")
        else:
            outside = [feature for feature, value in stats.items()
                       if not report["numeric_ranges"][feature][0] <= value <= report["numeric_ranges"][feature][1]]
            if outside:
                st.info("This historical window has statistics outside the model's training ranges.")
            else:
                features = {"player": player, "map": game_map, "opponent": opponent, "best_of": best_of, **stats}
                inputs = pd.DataFrame([features], columns=report["features"])
                probability = float(model.predict_proba(inputs)[0, 1])
                threshold = report["selected_threshold"]
                st.metric("Chance of even or positive K/D", f"{probability:.1%}")
                if probability >= threshold:
                    st.success(f"Make the prediction · {threshold:.0%} cutoff")
                else:
                    st.info(f"Skip the prediction · {threshold:.0%} cutoff")
                st.caption("Even or positive means at least as many kills as deaths on this map.")
        if (day, player, opponent, game_map, best_of) == (DEMO_DATE, "donk", "MOUZ", "Mirage", 3):
            with st.expander("Actual result · Stage 3 demo"):
                st.write("Donk finished 21–7 in Spirit’s 13–2 win on Mirage.")
                st.markdown("[HLTV match results](https://www.hltv.org/matches/2400788/mouz-vs-spirit-pgl-major-singapore-2026)")

    st.subheader("Form before the matchup")
    recent, opposition, head = st.columns(3)
    with recent:
        st.markdown(f"**{player} · recent maps**")
        if player_maps:
            positives = sum(row["kills"] >= row["deaths"] for row in player_maps)
            st.metric("Even or positive", f"{positives} of {len(player_maps)}")
            st.caption(f"Last recorded map: {short_date(player_maps[-1]['date'])}")
            if len(player_maps) == 10:
                baseline = "make the prediction" if positives / 10 >= report["recent_form_threshold"] else "skip the prediction"
                st.caption(f"Recent-form rule: {baseline}.")
        else:
            st.write("No recorded player maps before this day.")
    with opposition:
        st.markdown(f"**{opponent} · recent team maps**")
        if team_maps:
            margins = [row["rounds_for"] - row["rounds_against"] for row in team_maps]
            st.metric("Team map wins", f"{sum(value > 0 for value in margins)} of {len(team_maps)}")
            st.caption(f"Last recorded map: {short_date(team_maps[-1]['date'])} · {mean(margins):+.1f} avg. round margin")
        else:
            st.write("No recorded team maps before this day.")
    with head:
        st.markdown(f"**{player} vs. {opponent}**")
        if head_to_head:
            positives = sum(row["kills"] >= row["deaths"] for row in head_to_head)
            st.metric("Head-to-head even or positive", f"{positives} of {len(head_to_head)}")
            st.caption(f"Last meeting: {short_date(head_to_head[-1]['date'])} · Up to 10 maps across all map names")
        else:
            st.write("No recorded head-to-head maps before this day.")

    with st.expander("See the maps behind these numbers"):
        if player_maps:
            st.markdown(f"**{player} · recent maps**")
            st.dataframe(pd.DataFrame(reversed(player_maps)), hide_index=True)
        if stats is not None:
            st.markdown("**Player form inputs used by the model**")
            st.write(
                f"{stats[HISTORY_RATE]:.0%} even or positive · "
                f"{stats['history_mean_kd_difference_last10']:+.2f} avg. K–D · "
                f"{stats['history_sd_kd_difference_last10']:.2f} K–D standard deviation · "
                f"{stats['history_mean_adr_last10']:.2f} ADR · "
                f"{stats['history_mean_kast_pct_last10']:.2f}% KAST"
            )
        if team_maps:
            st.markdown(f"**{opponent} · recent team maps**")
            st.dataframe(pd.DataFrame(reversed(team_maps)), hide_index=True)
        if head_to_head:
            st.markdown("**Player vs. opponent · recent meetings**")
            st.dataframe(pd.DataFrame(reversed(head_to_head)), hide_index=True)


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
    st.write("Use this as a talking point after the map veto. Choose the matchup date and review the source cutoff, the player's available maps, and the opponent's form. Team form and head-to-head summarize past results.")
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
        for feature, (low, high) in report["numeric_ranges"].items():
            low, high = report["numeric_ranges"][feature]
            bound_rows.append({"Historical input": feature.removeprefix("history_").removesuffix("_last10").replace("_", " "), "Min": f"{low:.2f}", "Max": f"{high:.2f}"})
        st.dataframe(pd.DataFrame(bound_rows), hide_index=True)


def main():
    st.set_page_config(page_title="Singapore Major Desk Forecast", layout="wide")
    st.title("Singapore Major Desk Forecast")
    st.write("For a CS2 broadcast analyst deciding whether to predict that a player will finish even or positive on one map.")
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




