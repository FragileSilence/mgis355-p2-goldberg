# Data note

The source is Maxim (ektarr)'s [Counter-Strike Pro Matches](https://www.kaggle.com/datasets/ektarr/counter-strike-pro-matches) dataset, listed as [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) in the prepared source metadata. The source archive was downloaded from Kaggle and its match records were converted to CSV. The shared derivative, data/cs2_player_maps.csv, retains 18 columns and 4,923 player-map rows. It uses internal series grouping numbers in place of source IDs, reduces timestamps to dates, and includes public esports handles and omits legal names and source player IDs. The source attribution and CC BY-SA 4.0 license apply to the derived CSV.

| Data issue | Handling |
|---|---|
| Series totals are mixed in with single-map records. | Discarded 11,432 series-total records from the original 24,001 source records before preparing map-level observations. |
| Some records describe an invalid or unfinished map. | Excluded 40 such source records before computing player-map outcomes. |
| A few rows have fewer than ten eligible prior maps. | Kept them in the prepared CSV, marked them ineligible, and excluded nine rows from training, validation, and test. |

Each target is reconstructed from the map kills and deaths. The historical features summarize the last ten prior available maps, using an earlier UTC date than the current series. Some professional matches are missing from the source, so this history reflects available records.

The app's player_profiles.json contains dated records for 30 players and 57 teams from January 14, 2025 to November 7, 2026. It has 9,790 player-map records and 9,934 team-map records. A team map is counted once per team using the unique match and game key. The lookup stores public stage handles, past map names, opponents, and required performance statistics. It drops source IDs and legal names. The app uses maps before the selected UTC day. This derivative uses the same attribution and license. Run build_history.py with the original Kaggle archive to reproduce it.
