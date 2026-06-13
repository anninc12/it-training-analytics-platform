# Databricks notebook source
# DBTITLE 1,Load Monitoring Results
monitoring_df = spark.table("training_project.model_monitoring_results")

display(monitoring_df)

monitor = monitoring_df.collect()[0]

baseline_auc = monitor["baseline_auc"]
new_auc = monitor["new_auc"]
performance_drop = monitor["performance_drop"]

print("Baseline AUC:", baseline_auc)
print("New AUC:", new_auc)
print("Performance Drop:", performance_drop)

# COMMAND ----------

# DBTITLE 1,Drift Decision
drift_threshold = 0.05

if performance_drop > drift_threshold:
    retrain_required = True
    print("⚠ Drift Detected — Retraining Required")
else:
    retrain_required = False
    print("✅ Model Stable — Retraining Not Required")

# COMMAND ----------

# DBTITLE 1,Load Latest Gold ML Data
from pyspark.sql.functions import *

df = spark.table("training_project.gold_ml_features")

# Create label (IMPORTANT - same as training notebook)
df = df.withColumn(
    "label",
    when(col("training_effectiveness").isin("YES", "HIGH", "EFFECTIVE"), 1)
    .otherwise(0)
)

df = df.dropna(subset=["label"])

display(df.limit(10))
print("Dataset Count:", df.count())

# COMMAND ----------

# DBTITLE 1,Feature Engineering
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml import Pipeline

# Indexers (same as ML notebook)
type_indexer = StringIndexer(
    inputCol="training_type",
    outputCol="training_type_index",
    handleInvalid="keep"
)

difficulty_indexer = StringIndexer(
    inputCol="difficulty_level",
    outputCol="difficulty_index",
    handleInvalid="keep"
)

# Same feature columns (IMPORTANT)
feature_cols = [
    "age",
    "experience_years",
    "duration_days",
    "pre_test_score",
    "post_test_score",
    "attendance_percentage",
    "satisfaction_score",
    "score_improvement",
    "productivity_gain",
    "training_type_index",
    "difficulty_index"
]

assembler = VectorAssembler(
    inputCols=feature_cols,
    outputCol="features",
    handleInvalid="skip"
)

# COMMAND ----------

# DBTITLE 1,Train/Test Split
train_data, test_data = df.randomSplit([0.8, 0.2], seed=42)

print("Train:", train_data.count())
print("Test:", test_data.count())

if train_data.count() == 0 or test_data.count() == 0:
    raise Exception("❌ Train/Test dataset is empty — check data!")

# COMMAND ----------

# DBTITLE 1,Retrain Model
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from mlflow.models.signature import infer_signature

import mlflow
import mlflow.spark

if retrain_required:

    rf = RandomForestClassifier(
        labelCol="label",
        featuresCol="features",
        numTrees=150,
        maxDepth=10
    )

    pipeline = Pipeline(stages=[
        type_indexer,
        difficulty_indexer,
        assembler,
        rf
    ])

    with mlflow.start_run(run_name="Retrained_Model") as run:

        model = pipeline.fit(train_data)

        predictions = model.transform(test_data)

        evaluator = BinaryClassificationEvaluator(
            labelCol="label",
            metricName="areaUnderROC"
        )

        auc_score = evaluator.evaluate(predictions)

        mlflow.log_metric("AUC", auc_score)

        # Signature
        signature = infer_signature(
            train_data.limit(10).toPandas(),
            predictions.select("prediction").limit(10).toPandas()
        )

        mlflow.spark.log_model(
            model,
            "retrained_model",
            signature=signature,
            dfs_tmpdir="/Volumes/workspace/training_project/l&d_datas/mlflow_tmp"
        )

        new_run_id = run.info.run_id

        print("✅ New Model AUC:", auc_score)

else:
    print("⛔ Skipping retraining (no drift)")

# COMMAND ----------

# DBTITLE 1,Register New Model
if retrain_required:

    model_uri = f"runs:/{new_run_id}/retrained_model"

    mlflow.register_model(
        model_uri,
        "trainingeffectivenessmodel"
    )

    print("✅ New Model Version Registered Successfully")

else:
    print("No retraining performed.")

# COMMAND ----------

# DBTITLE 1,Final Report
from pyspark.sql import Row

report = spark.createDataFrame([
    Row(
        baseline_auc=float(baseline_auc),
        new_auc=float(new_auc),
        performance_drop=float(performance_drop),
        retraining_triggered=bool(retrain_required)
    )
])

display(report)