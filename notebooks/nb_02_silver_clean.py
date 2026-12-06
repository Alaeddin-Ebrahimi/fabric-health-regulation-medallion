#!/usr/bin/env python
# coding: utf-8

# ## nb_02_silver_clean
# 
# null

# In[ ]:


# Silver: trim text, cast dates, merge initial + 30 days of changes, keep the latest row per key, log data quality
from pyspark.sql import functions as F, Window as W
meta = ["_source_file", "_ingest_ts", "_batch_id", "_load_date", "Operation"]
spec = {"practitioners": ("PractitionerID", "bronze_practitioner_changes", ["RegistrationDate"]), "registrations": ("RegistrationID", "bronze_registration_changes", ["StartDate", "ExpiryDate"]), "notifications": ("NotificationID", "bronze_notifications_incremental", ["NotificationDate"]), "investigations": ("InvestigationID", None, ["StartDate", "EndDate"])}
def to_dt(c): return F.coalesce(F.to_date(c, "yyyy-MM-dd"), F.to_date(c, "dd/MM/yyyy"), F.to_date(c, "yyyy/MM/dd"))
def trim_all(df): return df.select([F.trim(F.col(c)).alias(c) if t == "string" else F.col(c) for c, t in df.dtypes])
def src(e, inc): base = spark.table(f"bronze_{e}").withColumn("_load_date", F.lit("1900-01-01")).withColumn("Operation", F.lit("INSERT")); return base.unionByName(spark.table(inc), allowMissingColumns=True) if inc else base
def latest(df, k): return df.filter(F.col(k).isNotNull() & (F.col(k) != "")).withColumn("_rn", F.row_number().over(W.partitionBy(k).orderBy(to_dt("LastUpdated").desc_nulls_last(), F.col("_load_date").desc()))).filter("_rn = 1").drop("_rn")
def build(e): k, inc, dates = spec[e]; raw = trim_all(src(e, inc)); out = latest(raw, k).filter(F.coalesce(F.col("Operation"), F.lit("")) != "DELETE"); out = out.select([to_dt(c).alias(c) if c in dates + ["LastUpdated"] else F.col(c) for c in out.columns if c not in meta]).withColumn("_silver_ts", F.current_timestamp()); out.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(f"silver_{e}"); s = spark.table(f"silver_{e}"); n_in = raw.count(); n_out = s.count(); return (e, n_in, n_out, n_in - n_out, s.filter(F.col(dates[0]).isNull()).count())
dq = [build(e) for e in spec]
spark.createDataFrame(dq, "entity string, rows_in long, rows_out long, rows_removed long, null_primary_date long").withColumn("check_ts", F.current_timestamp()).write.mode("append").saveAsTable("silver_dq_results")
print("orphan investigations:", spark.table("silver_investigations").join(spark.table("silver_practitioners"), "PractitionerID", "left_anti").count(), "| orphan notifications:", spark.table("silver_notifications").join(spark.table("silver_practitioners"), "PractitionerID", "left_anti").count())
spark.table("silver_dq_results").orderBy(F.desc("check_ts")).show(4, truncate=False)


# In[ ]:


# Check: what kind of changes arrived each day (INSERT vs UPDATE) and do UPDATE keys exist in the initial load?
[print(t, {r["Operation"]: r["count"] for r in spark.table(t).groupBy("Operation").count().collect()}, "| keys already in initial load:", spark.table(t).join(spark.table(b), k, "left_semi").count()) for t, b, k in [("bronze_practitioner_changes", "bronze_practitioners", "PractitionerID"), ("bronze_registration_changes", "bronze_registrations", "RegistrationID"), ("bronze_notifications_incremental", "bronze_notifications", "NotificationID")]]


# In[ ]:




