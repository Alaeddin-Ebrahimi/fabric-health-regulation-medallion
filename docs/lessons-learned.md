# Lessons learned

1. **Trial capacity allows one Spark session at a time in practice.** Two notebooks running together, or one starting right as another stops, fails with HTTP 430 TooManyRequestsForCapacity. To fix it, stop interactive sessions (the notebook stop button, or the Monitor hub) and add retries to pipeline notebook activities.
2. **Direct Lake relationships added through TMDL need a model refresh.** Until you refresh, visuals show "relationship ... does not hold any data because it needs to be recalculated". Use Refresh now on the semantic model.
3. **TMDL view is quicker than drag-and-drop for relationships.** One `createOrReplace` script creates all 6 relationships and can be kept in source control.
4. **Line charts default to sorting by the measure.** A YearMonth axis has to be set to *Sort by YearMonth, ascending*, or the chart reads as a spike followed by a flat line.
5. **Incremental files need an Operation column (INSERT, UPDATE, DELETE).** Silver keeps the latest version per key, using LastUpdated then `_load_date`, and drops DELETE rows.
6. **Dirty data is intentional.** `nb_00_generate_data` plants bad records: a duplicate practitioner, a blank Profession (P_BAD_001), State "Victoria" instead of "VIC" (P_BAD_002), RegistrationStatus "active" in lower case (P_BAD_003) and a notification dated 2030-01-01 (N_BAD_FUTURE). Silver removes the duplicate, but the other four still reach gold. Standardising them is the next silver task.
7. **Use the file manifest to check bronze.** Comparing manifest counts with bronze row counts shows whether duplicates came from the source or from ingestion.
