# Chess Analytics — dbt Project

Analytics engineering project analyzing my own chess.com game history (3,800+ games) 
using dbt and BigQuery. Built to explore real questions about my play, and to 
demonstrate dbt fundamentals (staging/intermediate/marts layering, incremental models, 
snapshots, testing) on a non-trivial dataset.

## Business questions

- Which openings do I win most with, and how does that compare to the global 
  average at my rating band?
- How does performance differ by time control?
- Do I show measurable "tilt" — worse play after a loss or win streak?
- How does time management change under time pressure?
- What does my rating trajectory look like, and are there inflection points?

## Data sources

- [chess.com Public API](https://www.chess.com/news/view/published-data-api) — 
  game history, PGN, ratings
- ECO code reference table (opening classification)
- [Lichess Opening Explorer API](https://lichess.org/api#tag/Opening-Explorer) — 
  benchmark win rates by opening/rating band

## Architecture