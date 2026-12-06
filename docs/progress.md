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
| Pipeline | Done | nb_01 → nb_02 → nb_03 → nb_04 with retries (2 × 60 s) |
| Pipeline schedule | Done | Daily at 6:00 AM Sydney time |
| DAX measures | Done | 7 measures in [semantic-model/measures.dax](../semantic-model/measures.dax) |
| Report page 2 | Done | "Investigations and registrations": KPI cards (Active Registrations, Avg Investigation Days, % Notifications Investigated, Open Investigations), investigations by outcome, active registrations by state (8 clean state codes) |
| Silver standardisation | Done | nb_02 cell 3: State names to codes, title-case statuses, blank Profession to Unknown (3 rows fixed), future-dated notification quarantined to silver_quarantine. Logged in silver_dq_fixes |
| Fabric Git integration | To do | Connect the workspace to this repo for automatic item sync |
| Data as a Service: alerts | Done | nb_04_gold_alerts: gold_alert_rules, gold_alerts, gold_alert_outbox. First run as of 2026-01-30: 55 expiry, 84 threshold, plus critical-open and long-investigation alerts. See [data-as-a-service.md](data-as-a-service.md) |
| Email delivery | In progress | Lookup → ForEach → Office 365 Outlook. Needs a one-time sign-in to the Outlook connection |
| Fabric app (Rayfin) | Planned | Health Regulation Alert Desk. See [fabric-app-governed-vibe-coding.md](fabric-app-governed-vibe-coding.md) |
