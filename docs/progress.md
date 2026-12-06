# Progress tracker

| Stage | Status | Notes |
|---|---|---|
| Workspace and lakehouse | Done | Fabric_Health_Regulation_Practice / HealthRegulationLakehouse |
| Synthetic data generator | Done | nb_00_generate_data |
| Bronze: initial CSV load | Done | nb_01 |
| Bronze: incremental drops and API JSON | Done | nb_01, cells 3 to 6 |
| Silver: clean, dedupe, change handling | Done | nb_02, silver_dq_results |
| Gold: star schema | Done | nb_03, 2 dimensions and 3 facts |
| Semantic model (Direct Lake) | Done | 6 relationships through TMDL |
| Report | Done | Trend sorted by YearMonth, profession bar chart |
| Pipeline | Done | nb_01 → nb_02 → nb_03 with retries |
| Pipeline schedule | To do | Daily schedule not switched on yet |
| DAX measures | To do | e.g. Open Investigations, Avg Investigation Days, % with Investigation |
| Report page 2 | To do | Investigations outcomes, registrations by state |
| Silver standardisation | To do | Map State names to codes, title-case statuses, flag blank Profession and future dates (planted P_BAD_00x, N_BAD_FUTURE) |
| Fabric Git integration | To do | Connect the workspace to this repo for automatic item sync |
