# Build log

The order the build was done in, with the screenshot or clip for each step. Clips are GIFs recorded in the browser for the Data with Ala videos and aren't stored in this repo.

| # | Step | Evidence |
|---|---|---|
| 1 | Generate synthetic data into `Files/health_regulation_data` (initial_load, 30 incremental day folders, api, metadata) | nb_00_generate_data |
| 2 | Bronze initial load: one Delta table per CSV with audit columns | nb_01 cells 1–2 |
| 3 | Inventory of the Files area and a look at the manifest, an incremental day and the API JSON | screenshots 02–04 |
| 4 | Bronze for incremental drops (`_load_date` from the folder name) and API JSON (`explode("data")`) | screenshot 05 |
| 5 | Profile for silver: Operation column, duplicate keys | screenshot 06 |
| 6 | Silver: union initial and incremental, keep latest per key, drop DELETEs, parse dates, trim, write silver_dq_results | screenshots 07, 09, 10 |
| 7 | Hit HTTP 430 on the trial capacity and fixed it by stopping the other session | screenshot 08 |
| 8 | Gold star schema: 2 dimensions and 3 facts | clip 03 |
| 9 | Direct Lake semantic model on the gold tables | clip 04 |
| 10 | Relationships through a TMDL view script, then the diagram | clips 05, 06 |
| 11 | "Relationship needs recalculation" error, fixed with a model refresh | clip 07 |
| 12 | Report: notifications by month and by profession | clip 08 |
| 13 | Line chart sorted by YearMonth ascending | clip 10 |
| 14 | Pipeline nb_01 → nb_02 → nb_03 on success | clip 09 |
| 15 | First run failed at gold with 430. Added 2 retries 60 s apart; the second run succeeded on the retry | clip 11, screenshot 11 |
