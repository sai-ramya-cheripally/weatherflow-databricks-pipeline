# Databricks notebook source
# "functions" gives us column operations, with the short name "F".
from pyspark.sql import functions as F

# Read the cleaned data.
df = spark.table("workspace.weatherflow.silver_weather")

# A dictionary: check name -> number of bad rows or groups.
# filter() keeps rows matching a condition; count() counts them.
# "|" means OR; isNull() finds missing values.
checks = {
    # 1 if the table is empty, otherwise 0. int() turns True/False into 1/0.
    "table_is_empty": int(df.count() == 0),

    # Important columns must not be missing.
    "missing_values": df.filter(
        F.col("forecast_time").isNull()
        | F.col("temperature_c").isNull()
        | F.col("humidity_pct").isNull()
        | F.col("precipitation_mm").isNull()
    ).count(),

    # ~ means NOT; between() checks a range, including both ends.
    "bad_temperature": df.filter(~F.col("temperature_c").between(-50, 60)).count(),
    "bad_humidity": df.filter(~F.col("humidity_pct").between(0, 100)).count(),
    "negative_rain": df.filter(F.col("precipitation_mm") < 0).count(),

    # groupBy() groups rows; a group larger than 1 is a duplicate.
    "duplicates": df.groupBy("latitude", "longitude", "forecast_time")
                    .count().filter(F.col("count") > 1).count(),

    # Each place should have 24 hours per date.
    "incomplete_days": df.groupBy(
        "latitude", "longitude", F.to_date("forecast_time")
    ).count().filter(F.col("count") != 24).count(),
}

# "for" repeats for every item; items() gives each name and value.
for name, bad in checks.items():
    # "PASS" if nothing is bad, otherwise "FAIL".
    print(f"{name}: {'PASS' if bad == 0 else 'FAIL'} ({bad})")

# Collect the names of the failed checks into a list.
failed = [name for name, bad in checks.items() if bad > 0]

# "raise" stops with an error, so a scheduled job is marked as failed.
if failed:
    raise ValueError(f"Data quality checks failed: {failed}")