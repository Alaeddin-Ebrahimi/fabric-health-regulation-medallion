# pl_health_regulation_daily

| Order | Activity | Notebook | Depends on | Retries |
|---|---|---|---|---|
| 1 | Run nb_01_bronze_ingest | nb_01_bronze_ingest | none | 0 |
| 2 | Run nb_02_silver_clean | nb_02_silver_clean | 1 succeeded | 2, 60 s apart |
| 3 | Run nb_03_gold_model | nb_03_gold_model | 2 succeeded | 2, 60 s apart |

Why the retries: on a trial capacity, the next notebook can ask for a Spark session before the previous one has released its cores. Fabric then returns HTTP 430 TooManyRequestsForCapacity, which is what failed the gold step on the first run. A retry after 60 seconds gets through.

Not scheduled yet. Add a daily schedule from the Schedule button once you're happy with the run.
