#!/usr/bin/env python
# coding: utf-8

# ## nb_03_gold_model
# 
# null

# In[1]:


# Gold: star schema for reporting - practitioner + date dimensions, notification / investigation / registration facts
from pyspark.sql import functions as F
def save(df, name): df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(name); print(name, spark.table(name).count())
p, n, i, r = [spark.table(f"silver_{e}") for e in ["practitioners", "notifications", "investigations", "registrations"]]; key = lambda c: F.date_format(c, "yyyyMMdd").cast("int")
save(p.select("PractitionerID", F.concat_ws(" ", "FirstName", "LastName").alias("PractitionerName"), "Profession", "State", "RegistrationStatus", "RegistrationDate"), "gold_dim_practitioner")
bounds = n.select(F.min("NotificationDate").alias("lo"), F.max("NotificationDate").alias("hi")).union(i.select(F.min("StartDate"), F.max("EndDate"))).union(r.select(F.min("StartDate"), F.max("ExpiryDate"))).agg(F.min("lo").alias("lo"), F.max("hi").alias("hi"))
save(bounds.select(F.explode(F.sequence("lo", "hi")).alias("Date")).select("Date", key("Date").alias("DateKey"), F.year("Date").alias("Year"), F.quarter("Date").alias("Quarter"), F.month("Date").alias("Month"), F.date_format("Date", "MMM").alias("MonthName"), F.date_format("Date", "yyyy-MM").alias("YearMonth")), "gold_dim_date")
save(n.join(i.dropDuplicates(["NotificationID"]).select("NotificationID", "InvestigationID", "Outcome"), "NotificationID", "left").select("NotificationID", "PractitionerID", "NotificationDate", key("NotificationDate").alias("DateKey"), "Category", "Severity", "Status", "State", "Profession", F.col("InvestigationID").isNotNull().cast("int").alias("HasInvestigation"), "Outcome"), "gold_fact_notifications")
save(i.select("InvestigationID", "NotificationID", "PractitionerID", "StartDate", "EndDate", key("StartDate").alias("DateKey"), F.datediff("EndDate", "StartDate").alias("DurationDays"), F.col("EndDate").isNull().cast("int").alias("IsOpen"), "Outcome", "ActionTaken"), "gold_fact_investigations")
save(r.select("RegistrationID", "PractitionerID", "Profession", "RegistrationType", "StartDate", "ExpiryDate", key("StartDate").alias("DateKey"), "Status", (F.col("ExpiryDate") >= F.current_date()).cast("int").alias("IsCurrent")), "gold_fact_registrations")


# In[ ]:




