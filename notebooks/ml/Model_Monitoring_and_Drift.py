# Databricks notebook source
# DBTITLE 1,LOAD GOLD ML DATA
from pyspark.sql.functions import *

df = spark.table("training_project.gold_ml_features")

print("Total Records:", df.count())

display(df.limit(10))

# COMMAND ----------

# DBTITLE 1,BASELINE STATISTICS
from pyspark.sql.functions import avg, count

baseline_stats = df.select(

    avg("age").alias("avg_age"),
    avg("experience_years").alias("avg_experience"),
    avg("duration_days").alias("avg_duration"),
    avg("attendance_percentage").alias("avg_attendance"),
    avg("satisfaction_score").alias("avg_satisfaction"),
    avg("score_improvement").alias("avg_improvement"),
    avg("productivity_gain").alias("avg_productivity"),

    count("*").alias("record_count")

)

display(baseline_stats)

# COMMAND ----------

# DBTITLE 1,SAVE BASELINE
baseline_stats.write.format("delta") \
.mode("overwrite") \
.option("overwriteSchema","true") \
.saveAsTable("training_project.model_baseline_stats")

print("✅ Baseline statistics stored successfully")

# COMMAND ----------

# DBTITLE 1,SIMULATE NEW DATA
new_data = df.orderBy(rand()).limit(int(df.count()*0.3))

new_data.write.format("delta") \
.mode("overwrite") \
.option("overwriteSchema","true") \
.saveAsTable("training_project.new_incoming_data")

display(new_data.limit(10))

print("New incoming data records:", new_data.count())

# COMMAND ----------

# DBTITLE 1,NEW DATA STATS
new_stats = new_data.select(

    avg("age").alias("new_avg_age"),
    avg("experience_years").alias("new_avg_experience"),
    avg("duration_days").alias("new_avg_duration"),
    avg("attendance_percentage").alias("new_avg_attendance"),
    avg("satisfaction_score").alias("new_avg_satisfaction"),
    avg("score_improvement").alias("new_avg_improvement"),
    avg("productivity_gain").alias("new_avg_productivity"),

    count("*").alias("new_record_count")

)

display(new_stats)

# COMMAND ----------

# DBTITLE 1,COMPARE BASELINE vs NEW
baseline = spark.table("training_project.model_baseline_stats")

baseline_renamed = baseline.select(

    col("avg_age").alias("base_age"),
    col("avg_experience").alias("base_experience"),
    col("avg_duration").alias("base_duration"),
    col("avg_attendance").alias("base_attendance"),
    col("avg_satisfaction").alias("base_satisfaction"),
    col("avg_improvement").alias("base_improvement"),
    col("avg_productivity").alias("base_productivity"),
    col("record_count").alias("base_record_count")

)

comparison = baseline_renamed.crossJoin(new_stats)

display(comparison)

# COMMAND ----------

# DBTITLE 1,DRIFT CHECK
from pyspark.sql.functions import abs

drift_check = comparison.select(

    abs(col("base_age") - col("new_avg_age")).alias("age_diff"),
    abs(col("base_experience") - col("new_avg_experience")).alias("experience_diff"),
    abs(col("base_duration") - col("new_avg_duration")).alias("duration_diff"),
    abs(col("base_attendance") - col("new_avg_attendance")).alias("attendance_diff"),
    abs(col("base_satisfaction") - col("new_avg_satisfaction")).alias("satisfaction_diff"),
    abs(col("base_improvement") - col("new_avg_improvement")).alias("improvement_diff"),
    abs(col("base_productivity") - col("new_avg_productivity")).alias("productivity_diff")

)

display(drift_check)

# COMMAND ----------

# DBTITLE 1,LOAD REGISTERED MODEL
import mlflow
import mlflow.spark

model_name = "trainingeffectivenessmodel"
model_version = "2"   # ⚠️ CHANGE if needed

model_uri = f"models:/{model_name}/{model_version}"

loaded_model = mlflow.spark.load_model(
    model_uri,
    dfs_tmpdir="/Volumes/workspace/training_project/l&d_datas/mlflow_tmp"
)

print("✅ Model Loaded Successfully")

# COMMAND ----------

# DBTITLE 1,PREDICT NEW DATA
new_data = spark.table("training_project.new_incoming_data")

# Add label column (IMPORTANT)
new_data = new_data.withColumn(
    "label",
    when(col("training_effectiveness").isin("YES","HIGH","EFFECTIVE"), 1)
    .otherwise(0)
)

predictions_new = loaded_model.transform(new_data)

display(predictions_new.select(
    "label",
    "prediction",
    "probability"
))

# COMMAND ----------

# DBTITLE 1,EVALUATE NEW MODEL
from pyspark.ml.evaluation import BinaryClassificationEvaluator

evaluator = BinaryClassificationEvaluator(
    labelCol="label",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

new_auc = evaluator.evaluate(predictions_new)

print("📊 New Model AUC:", new_auc)

# COMMAND ----------

# DBTITLE 1,DRIFT DECISION LOGIC
baseline_auc = spark.table("training_project.model_monitoring_results") \
    .select("baseline_auc").first()[0] 
drift_threshold = 0.05

performance_drop = baseline_auc - new_auc

print("Baseline AUC:", baseline_auc)
print("New AUC:", new_auc)
print("Performance Drop:", performance_drop)

if performance_drop > drift_threshold:
    print("⚠ ALERT: Model Performance Drift Detected")
    print("⚠ Retraining Pipeline Should Be Triggered")
else:
    print("✅ Model Performance Stable")

# COMMAND ----------

# DBTITLE 1,SAVE MONITORING RESULT
from pyspark.sql import Row

monitoring_result = spark.createDataFrame([

    Row(
        baseline_auc=float(baseline_auc),
        new_auc=float(new_auc),
        performance_drop=float(performance_drop)
    )

])

monitoring_result.write.format("delta") \
.mode("overwrite") \
.option("overwriteSchema","true") \
.saveAsTable("training_project.model_monitoring_results")

display(monitoring_result)