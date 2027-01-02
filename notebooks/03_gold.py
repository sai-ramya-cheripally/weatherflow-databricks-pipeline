# Databricks notebook source
# MAGIC %sql
# MAGIC -- CREATE OR REPLACE TABLE builds the table, replacing any older version.
# MAGIC -- AS saves the result of the SELECT below into it.
# MAGIC CREATE OR REPLACE TABLE workspace.weatherflow.gold_daily_weather AS
# MAGIC SELECT
# MAGIC   latitude,                                    -- location
# MAGIC   longitude,
# MAGIC   CAST(forecast_time AS DATE) AS weather_date, -- keep only the date
# MAGIC   ROUND(MIN(temperature_c), 1) AS min_temp_c,  -- lowest temperature
# MAGIC   ROUND(MAX(temperature_c), 1) AS max_temp_c,  -- highest temperature
# MAGIC   ROUND(AVG(temperature_c), 1) AS avg_temp_c,  -- average; ROUND keeps 1 decimal
# MAGIC   ROUND(AVG(humidity_pct), 1) AS avg_humidity_pct,
# MAGIC   ROUND(SUM(precipitation_mm), 1) AS total_precipitation_mm, -- day's total
# MAGIC   COUNT(*) AS hours_recorded                   -- number of hourly rows
# MAGIC FROM workspace.weatherflow.silver_weather      -- the source table
# MAGIC -- GROUP BY makes one summary row for each place and date.
# MAGIC GROUP BY latitude, longitude, CAST(forecast_time AS DATE);
# MAGIC
# MAGIC -- Show the result, oldest date first.
# MAGIC SELECT * FROM workspace.weatherflow.gold_daily_weather
# MAGIC ORDER BY weather_date;