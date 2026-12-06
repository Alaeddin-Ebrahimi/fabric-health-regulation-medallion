#!/usr/bin/env python
# coding: utf-8

# ## nb_01_bronze_ingest
# 
# null

# In[1]:


# Profile (read-only): rows and columns of each raw CSV
base = "Files/health_regulation_data/initial_load"
files = ["investigations", "notifications", "practitioners", "registrations"]
profile = [(f, spark.read.option("header", True).csv(f"{base}/{f}.csv")) for f in files]
[print(f, "| rows:", d.count(), "| columns:", d.columns) for f, d in profile]


# In[2]:


# Bronze: raw copy as text + audit columns, one Delta table per file
from pyspark.sql import functions as F
import uuid
batch_id = str(uuid.uuid4())
[spark.read.option("header", True).csv(f"{base}/{f}.csv").withColumn("_source_file", F.lit(f"{f}.csv")).withColumn("_ingest_ts", F.current_timestamp()).withColumn("_batch_id", F.lit(batch_id)).write.mode("overwrite").format("delta").saveAsTable(f"bronze_{f}") for f in files]
[print(f"bronze_{f}", "rows:", spark.table(f"bronze_{f}").count()) for f in files]


# In[1]:


# Inventory: list every landing subfolder and its files (read-only)
subs = [s.path for t in notebookutils.fs.ls("Files") if t.isDir for s in notebookutils.fs.ls(t.path) if s.isDir]
[print(p.split("/Files/")[-1], "->", [(f.name, f.size) for f in notebookutils.fs.ls(p)]) for p in subs]


# In[2]:


# Peek: manifest, one incremental day, and the API JSON shape
print(notebookutils.fs.head("Files/health_regulation_data/metadata/data_manifest.json", 2000))
print([(f.name, f.size) for f in notebookutils.fs.ls("Files/health_regulation_data/incremental/2026-01-01")])
print(notebookutils.fs.head("Files/health_regulation_data/api/practitioners_api.json", 600))


# In[3]:


# Bronze incremental + API: 30 daily drops and 2 JSON API pages, kept raw with audit columns
from pyspark.sql import functions as F; import uuid; batch_id = str(uuid.uuid4()); inc = "Files/health_regulation_data/incremental"
incr = {"notifications": "bronze_notifications_incremental", "practitioners_changes": "bronze_practitioner_changes", "registration_changes": "bronze_registration_changes"}
[spark.read.option("header", True).csv(f"{inc}/*/{src}.csv").withColumn("_source_file", F.col("_metadata.file_path")).withColumn("_load_date", F.regexp_extract("_source_file", "incremental/([0-9-]+)/", 1)).withColumn("_ingest_ts", F.current_timestamp()).withColumn("_batch_id", F.lit(batch_id)).write.mode("overwrite").option("overwriteSchema", True).saveAsTable(t) for src, t in incr.items()]
[spark.read.option("multiline", True).json(f"Files/health_regulation_data/api/{n}_api.json").select(F.explode("data").alias("r")).select("r.*").withColumn("_source_file", F.lit(f"{n}_api.json")).withColumn("_ingest_ts", F.current_timestamp()).withColumn("_batch_id", F.lit(batch_id)).write.mode("overwrite").option("overwriteSchema", True).saveAsTable(f"bronze_api_{n}") for n in ["notifications", "practitioners"]]
[print(t, "rows:", spark.table(t).count()) for t in list(incr.values()) + ["bronze_api_notifications", "bronze_api_practitioners"]]


# In[4]:


# Profile for silver: incremental columns, a sample change row, and duplicate keys in bronze
[print(t, [c for c in spark.table(t).columns if not c.startswith("_")]) for t in ["bronze_notifications_incremental", "bronze_practitioner_changes", "bronze_registration_changes"]]
spark.table("bronze_practitioner_changes").drop("_source_file", "_batch_id", "_ingest_ts").show(3, truncate=False)
[print(t, k, "duplicate keys:", spark.table(t).groupBy(k).count().filter("count > 1").count()) for t, k in [("bronze_practitioners", "PractitionerID"), ("bronze_notifications", "NotificationID"), ("bronze_registrations", "RegistrationID"), ("bronze_investigations", "InvestigationID")]]


# In[ ]:




