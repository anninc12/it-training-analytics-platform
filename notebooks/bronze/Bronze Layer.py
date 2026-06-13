# Databricks notebook source
from pyspark.sql.functions import current_timestamp, col

# COMMAND ----------

# DBTITLE 1,Read User_Training_Registration
base_path = "/Volumes/workspace/training_project/l&d_datas/new_data/"
df_user_training = spark.read.format("csv") \
    .option("header", "true") \
    .option("inferSchema", "false") \
    .option("mode", "PERMISSIVE") \
     .load(base_path + "User_Training_Registration*.csv") \
    .withColumn("ingestion_time", current_timestamp()) \
    .withColumn("source_file", col("_metadata.file_path"))

display(df_user_training)

# COMMAND ----------

# DBTITLE 1,Save as Bronze Table
df_user_training.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.bronze_user_training")

# COMMAND ----------

# DBTITLE 1,Read Training_Programs
base_path = "/Volumes/workspace/training_project/l&d_datas/new_data/"
df_training_programs = spark.read.format("csv") \
    .option("header", "true") \
    .option("inferSchema", "false") \
    .option("mode", "PERMISSIVE") \
    .load(base_path + "Training_Programs*.csv")\
    .withColumn("ingestion_time", current_timestamp()) \
    .withColumn("source_file", col("_metadata.file_path"))

display(df_training_programs)

# COMMAND ----------

# DBTITLE 1,Save as Bronze Table
df_training_programs.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.bronze_training_programs")

# COMMAND ----------

# DBTITLE 1,Read Training_Performance_Feedback
base_path = "/Volumes/workspace/training_project/l&d_datas/new_data/"
df_performance_feedback = spark.read.format("csv") \
    .option("header", "true") \
    .option("inferSchema", "false") \
    .option("mode", "PERMISSIVE") \
    .load(base_path + "Training_Performance_Feedback*.csv")\
    .withColumn("ingestion_time", current_timestamp()) \
    .withColumn("source_file", col("_metadata.file_path"))

display(df_performance_feedback)

# COMMAND ----------

# DBTITLE 1,Save as Bronze Table
df_performance_feedback.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.bronze_performance_feedback")

# COMMAND ----------

# DBTITLE 1,Verify Tables
# MAGIC %sql
# MAGIC SHOW TABLES IN training_project;

# COMMAND ----------

# DBTITLE 1,Quick Data Check
# Read Bronze tables
bronze_user = spark.table("training_project.bronze_user_training")
bronze_training = spark.table("training_project.bronze_training_programs")
bronze_perf = spark.table("training_project.bronze_performance_feedback")

# Print counts
print("Bronze User Training Count:", bronze_user.count())
print("Bronze Training Programs Count:", bronze_training.count())
print("Bronze Performance Feedback Count:", bronze_perf.count())