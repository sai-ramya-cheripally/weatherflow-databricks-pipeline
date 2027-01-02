# Databricks notebook source
# PySpark's "functions" module has ready-made column operations.
# The short alias "F" is a common convention.
from pyspark.sql import functions as F

# The volume folder containing our raw JSON files.
source_path = "/Volumes/workspace/weatherflow/raw/"

# The table name, written as catalog.schema.table.
target_table = "workspace.weatherflow.bronze_weather"

# "spark" is the ready-made Spark session in Databricks notebooks.
# .read starts reading data.
# multiLine is needed because each JSON record spans many lines.
# .json() reads every JSON file in the folder into a DataFrame (a table).
raw_df = spark.read.option("multiLine", True).json(source_path)

# withColumn() adds a column. Bronze keeps the data as received,
# so we only add details about where and when it was loaded.
bronze_df = (
    raw_df
    # _metadata.file_path is the file each row came from.
    .withColumn("source_file", F.col("_metadata.file_path"))
    # current_timestamp() records the load time.
    .withColumn("ingested_at", F.current_timestamp())
)

# .write saves the DataFrame.
# "delta" is the Delta Lake table format.
# "overwrite" replaces the table, so reruns don't duplicate rows.
bronze_df.write.format("delta").mode("overwrite").saveAsTable(target_table)

# spark.table() reads the table back; display() shows it.
display(spark.table(target_table))