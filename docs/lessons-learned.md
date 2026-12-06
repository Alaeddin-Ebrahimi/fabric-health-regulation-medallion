# Lessons learned

1. **Trial capacity allows one Spark session at a time in practice.** Two notebooks running together, or one starting right as another stops, fails with HTTP 430 TooManyRequestsForCapacity. To fix it, stop interactive sessions (the notebook stop button, or the Monitor hub) and add retries to pipeline notebook activities.
2. **Direct Lake relationships added through TMDL need a model refresh.** Until you refresh, visuals show "relationship ... does not hold any data because it needs to be recalculated". Use Refresh now on the semantic model.
3. **TMDL view is quicker than drag-and-drop for relationships.** One `createOrReplace` script creates all 6 relationships and can be kept in source control.
4. **Line charts default to sorting by the measure.** A YearMonth axis has to be set to *Sort by YearMonth, ascending*, or the chart reads as a spike followed by a flat line.
5. **Incremental files need an Operation column (INSERT, UPDATE, DELETE).** Silver keeps the latest version per key, using LastUpdated then `_load_date`, and drops DELETE rows.
6. **Dirty data is intentional.** The generator adds duplicate keys, mixed date formats (yyyy-MM-dd, dd/MM/yyyy, yyyy/MM/dd) and padded strings, so silver has real work to do. One notification month shows as 2030-01, a future-dated outlier worth a DQ rule.
7. **Use the file manifest to check bronze.** Comparing manifest counts with bronze row counts shows whether duplicates came from the source or from ingestion.
