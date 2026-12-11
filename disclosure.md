# AI disclosure

I chose to predict whether a professional CS2 player finishes a map with at least as many kills as deaths. I included ties and chose a pre-match broadcast analyst as the user. ChatGPT helped prepare the data, write and run the training and evaluation notebook, and build and test the Streamlit app. It also drafted the supporting documentation and implemented and verified the matchup-date lookup.

I overrode ChatGPT's initial two-to-one cost assumption and gave a wrong call and a missed talking point equal weight. ChatGPT originally treated a wrong call as twice as costly. For this project that assumption gave too much weight to getting a pre-match entertainment prediction wrong. I also asked to include public handles after comparing the two model versions. The final validation-selected cutoff with handles and equal costs was 54%. I identified that a fixed recent-form snapshot was misleading for different matchup dates and asked for the player and opponent histories to use the same pre-match cutoff. I selected the December 6 Spirit–MOUZ Stage 3 matchup as the demo.

[Before submitting, replace this paragraph with what you personally reran or checked and the scenario you chose for your defense.]

