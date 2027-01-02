# Databricks notebook source
# "functions" holds column operations; "F" is its usual short name.
from pyspark.sql import functions as F
# "Window" lets us compare rows that belong to the same group.
from pyspark.sql.window import Window

# Read the bronze table into a DataFrame.
bronze_df = spark.table("workspace.weatherflow.bronze_weather")

# arrays_zip() pairs the lists by position: 1st time with 1st temperature, etc.
# explode() turns each pair into its own row.
# alias() gives a column a name.
exploded_df = bronze_df.select(
    "latitude", "longitude", "source_file", "ingested_at",
    F.explode(F.arrays_zip(
        F.col("hourly.time").alias("time"),
        F.col("hourly.temperature_2m").alias("temperature"),
        F.col("hourly.relative_humidity_2m").alias("humidity"),
        F.col("hourly.precipitation").alias("precipitation"),
    )).alias("h"),
)

# Pick clear column names and correct data types.
# to_timestamp() converts text to date-time; cast() changes a data type.
silver_df = exploded_df.select(
    "latitude",
    "longitude",
    F.to_timestamp("h.time", "yyyy-MM-dd'T'HH:mm").alias("forecast_time"),
    F.col("h.temperature").cast("double").alias("temperature_c"),
    F.col("h.humidity").cast("int").alias("humidity_pct"),
    F.col("h.precipitation").cast("double").alias("precipitation_mm"),
    "source_file",
    "ingested_at",
)

# Remove duplicates: for each place and hour, keep only the latest load.
# partitionBy() forms the groups; orderBy(... desc()) puts the newest first.
latest = Window.partitionBy("latitude", "longitude", "forecast_time") \
               .orderBy(F.col("ingested_at").desc(), F.col("source_file").desc())

silver_df = (
    silver_df
    .withColumn("rn", F.row_number().over(latest))  # number rows in each group
    .filter(F.col("rn") == 1)                       # keep the first one
    .drop("rn")                                     # remove the helper column
)

# Save as a Delta table, replacing any earlier version.
silver_df.write.format("delta").mode("overwrite") \
    .saveAsTable("workspace.weatherflow.silver_weather")

# Show the result in time order.
display(spark.table("workspace.weatherflow.silver_weather").orderBy("forecast_time"))