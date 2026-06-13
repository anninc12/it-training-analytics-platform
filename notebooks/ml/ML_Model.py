# Databricks notebook source
# DBTITLE 1,LOAD GOLD DATA
from pyspark.sql.functions import *

df = spark.table("training_project.gold_ml_features")
display(df.limit(10))

# COMMAND ----------

# DBTITLE 1,PREPARE DATA
df = df.withColumn(
    "label",
    when(col("training_effectiveness").isin("YES", "HIGH", "EFFECTIVE"), 1)
    .otherwise(0)
)

df = df.fillna({
    "age": 30,
    "experience_years": 2,
    "duration_days": 5,
    "pre_test_score": 50,
    "post_test_score": 60,
    "attendance_percentage": 75,
    "satisfaction_score": 3,
    "score_improvement": 10,
    "productivity_gain": 5
})

df = df.dropna(subset=["label"])

display(df.groupBy("label").count())

# COMMAND ----------

# DBTITLE 1,FORCE BALANCED DATA
from pyspark.sql.functions import rand
import builtins

df_0 = df.filter(col("label") == 0)
df_1 = df.filter(col("label") == 1)

count_0 = df_0.count()
count_1 = df_1.count()

min_count = builtins.min(count_0, count_1)

df_0 = df_0.orderBy(rand()).limit(min_count)
df_1 = df_1.orderBy(rand()).limit(min_count)

df = df_0.union(df_1)

# ✅ ADD HERE
print("Final dataset after balancing:", df.count())


# COMMAND ----------

# DBTITLE 1,FEATURE ENGINEERING
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml import Pipeline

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
    handleInvalid="skip"   # 🔥 IMPORTANT
)

# COMMAND ----------

# DBTITLE 1,TRAIN TEST SPLIT
train_data, test_data = df.randomSplit([0.8, 0.2], seed=42)

# Count + validation
train_count = train_data.count()
test_count = test_data.count()

print("Train:", train_count)
print("Test:", test_count)

if train_count == 0 or test_count == 0:
    raise Exception("❌ Train/Test dataset is empty")

# COMMAND ----------

# DBTITLE 1,Define Models
from pyspark.ml.classification import RandomForestClassifier, GBTClassifier

rf = RandomForestClassifier(
    labelCol="label",
    featuresCol="features",
    numTrees=150,
    maxDepth=10
)

gbt = GBTClassifier(
    labelCol="label",
    featuresCol="features",
    maxIter=100,
    maxDepth=6
)

pipeline_rf = Pipeline(stages=[type_indexer, difficulty_indexer, assembler, rf])
pipeline_gbt = Pipeline(stages=[type_indexer, difficulty_indexer, assembler, gbt])

# COMMAND ----------

# DBTITLE 1,EVALUATORS
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator

auc_eval = BinaryClassificationEvaluator(labelCol="label")

accuracy_eval = MulticlassClassificationEvaluator(labelCol="label", metricName="accuracy")
f1_eval = MulticlassClassificationEvaluator(labelCol="label", metricName="f1")
precision_eval = MulticlassClassificationEvaluator(labelCol="label", metricName="weightedPrecision")
recall_eval = MulticlassClassificationEvaluator(labelCol="label", metricName="weightedRecall")

# COMMAND ----------

# DBTITLE 1,MLFLOW SETUP
import mlflow
import mlflow.spark

mlflow.set_experiment("/Shared/training_effectiveness_model")

# COMMAND ----------

# DBTITLE 1,RANDOM FOREST
from mlflow.models.signature import infer_signature

with mlflow.start_run(run_name="RandomForest_Model") as run:

    model_rf = pipeline_rf.fit(train_data)

    predictions_rf = model_rf.transform(test_data)

    auc_rf = auc_eval.evaluate(predictions_rf)
    acc_rf = accuracy_eval.evaluate(predictions_rf)
    f1_rf = f1_eval.evaluate(predictions_rf)
    prec_rf = precision_eval.evaluate(predictions_rf)
    rec_rf = recall_eval.evaluate(predictions_rf)

    mlflow.log_metrics({
        "AUC": auc_rf,
        "Accuracy": acc_rf,
        "F1": f1_rf,
        "Precision": prec_rf,
        "Recall": rec_rf
    })

    signature_rf = infer_signature(
        train_data.limit(10).toPandas(),
        predictions_rf.select("prediction").limit(10).toPandas()
    )

    mlflow.spark.log_model(model_rf, 
        "random_forest_model", 
        signature=signature_rf,
        dfs_tmpdir="/Volumes/workspace/training_project/l&d_datas/mlflow_tmp")

    run_id_rf = run.info.run_id

# COMMAND ----------

# DBTITLE 1,GBT MODEL
with mlflow.start_run(run_name="GBT_Model") as run:

    model_gbt = pipeline_gbt.fit(train_data)

    predictions_gbt = model_gbt.transform(test_data)

    auc_gbt = auc_eval.evaluate(predictions_gbt)
    acc_gbt = accuracy_eval.evaluate(predictions_gbt)
    f1_gbt = f1_eval.evaluate(predictions_gbt)
    prec_gbt = precision_eval.evaluate(predictions_gbt)
    rec_gbt = recall_eval.evaluate(predictions_gbt)

    mlflow.log_metrics({
        "AUC": auc_gbt,
        "Accuracy": acc_gbt,
        "F1": f1_gbt,
        "Precision": prec_gbt,
        "Recall": rec_gbt
    })

    signature_gbt = infer_signature(
        train_data.limit(10).toPandas(),
        predictions_gbt.select("prediction").limit(10).toPandas()
    )

    mlflow.spark.log_model(model_gbt, 
            "gbt_model", 
            signature=signature_gbt,
            dfs_tmpdir="/Volumes/workspace/training_project/l&d_datas/mlflow_tmp")

    run_id_gbt = run.info.run_id

# COMMAND ----------

# DBTITLE 1,BEST MODEL SELECTION
if auc_gbt > auc_rf:
    best_predictions = predictions_gbt
    best_model_name = "GBT"
else:
    best_predictions = predictions_rf
    best_model_name = "RandomForest"
print(f"✅ Best Model Selected: {best_model_name}")

# COMMAND ----------

# DBTITLE 1,CONFUSION MATRIX
from sklearn.metrics import confusion_matrix, accuracy_score
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# ==========================================================
# ENSURE BEST MODEL EXISTS (SAFE CHECK)
# ==========================================================
try:
    best_predictions
except NameError:
    if auc_gbt > auc_rf:
        best_predictions = predictions_gbt
        best_model_name = "GBT"
    else:
        best_predictions = predictions_rf
        best_model_name = "RandomForest"

# ==========================================================
# DATA PREPARATION
# ==========================================================
pdf = best_predictions.select("label", "prediction").toPandas()

y_true = pdf["label"]
y_pred = pdf["prediction"]

cm = confusion_matrix(y_true, y_pred)
acc = accuracy_score(y_true, y_pred)

# ==========================================================
# NORMALIZED MATRICES
# ==========================================================
cm_recall = np.divide(
    cm.astype("float"),
    cm.sum(axis=1)[:, None],
    where=cm.sum(axis=1)[:, None] != 0
)

cm_precision = np.divide(
    cm.astype("float"),
    cm.sum(axis=0)[None, :],
    where=cm.sum(axis=0)[None, :] != 0
)

labels = ["Not Effective", "Effective"]

sns.set_theme(style="white", font_scale=1.2)

fig, axes = plt.subplots(2, 2, figsize=(16, 14))

# ==========================================================
# HEATMAP STYLE FUNCTION
# ==========================================================
def style_heatmap(data, ax, title, cmap, fmt=".2f"):

    sns.heatmap(
        data,
        annot=True,
        fmt=fmt,
        cmap=cmap,
        ax=ax,
        xticklabels=labels,
        yticklabels=labels,
        annot_kws={"size":16,"weight":"bold"},
        linewidths=0.5,
        linecolor="gray",
        cbar_kws={"shrink":1.0}
    )

    ax.set_title(title, fontsize=16, fontweight="bold", pad=15)
    ax.set_xlabel("Predicted label", fontsize=12, fontweight="bold")
    ax.set_ylabel("True label", fontsize=12, fontweight="bold")


# ==========================================================
# 1️⃣ CONFUSION MATRIX
# ==========================================================
style_heatmap(
    cm,
    axes[0,0],
    f"Confusion Matrix - {best_model_name}\nAccuracy: {acc:.2%}",
    "Blues",
    "d"
)

# ==========================================================
# 2️⃣ PRECISION MATRIX
# ==========================================================
style_heatmap(
    cm_precision,
    axes[0,1],
    "Normalized by Predicted (Precision)",
    "Greens"
)

# ==========================================================
# 3️⃣ RECALL MATRIX
# ==========================================================
style_heatmap(
    cm_recall,
    axes[1,0],
    "Normalized by True (Recall)",
    "Oranges"
)

# ==========================================================
# 4️⃣ MODEL SUMMARY PANEL
# ==========================================================
axes[1,1].axis("off")

total_samples = len(y_true)
class_counts = y_true.value_counts().to_dict()

summary_text = (
f"MODEL SUMMARY\n"
f"{'='*30}\n"
f"Model Used : {best_model_name}\n\n"
f"PERFORMANCE METRICS:\n"
f"• Accuracy : {acc:.4f}\n"
f"• AUC : {auc_rf:.4f} (RF) | {auc_gbt:.4f} (GBT)\n"
f"• F1-score : {f1_rf:.4f} (RF) | {f1_gbt:.4f} (GBT)\n"
f"• Precision : {prec_rf:.4f} (RF) | {prec_gbt:.4f} (GBT)\n"
f"• Recall : {rec_rf:.4f} (RF) | {rec_gbt:.4f} (GBT)\n\n"
f"DATA STATISTICS:\n"
f"• Total Samples : {total_samples}\n"
f"• Class 0 (Not Effective) : {class_counts.get(0,0)}\n"
f"• Class 1 (Effective) : {class_counts.get(1,0)}"
)

axes[1,1].text(
    0.0,
    1.0,
    summary_text,
    fontsize=14,
    family="monospace",
    fontweight="bold",
    va="top",
    transform=axes[1,1].transAxes
)

plt.tight_layout(pad=3.0)
plt.subplots_adjust(wspace=0.2, hspace=0.3)

plt.show()

# COMMAND ----------

# DBTITLE 1,MODEL COMPARISON
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==========================================================
# CREATE COMPARISON DATAFRAME
# ==========================================================
comparison_data = {
    "Model": ["RandomForest", "GradientBoostedTree"],
    "AUC": [auc_rf, auc_gbt],
    "Accuracy": [acc_rf, acc_gbt],
    "F1": [f1_rf, f1_gbt],
    "Precision": [prec_rf, prec_gbt],
    "Recall": [rec_rf, rec_gbt]
}

comparison_df = pd.DataFrame(comparison_data)

print("📊 Model Comparison Metrics")
display(comparison_df)

# ==========================================================
# BAR CHART VISUALIZATION
# ==========================================================
metrics = ["AUC", "Accuracy", "F1", "Precision", "Recall"]

x = np.arange(len(metrics))
width = 0.35

rf_vals = comparison_df.loc[
    comparison_df["Model"] == "RandomForest", metrics
].values.flatten()

gbt_vals = comparison_df.loc[
    comparison_df["Model"] == "GradientBoostedTree", metrics
].values.flatten()

plt.figure(figsize=(12, 7))

# Colors
rf_color = "#ff6f00"     # Orange
gbt_color = "#00c853"    # Green

bars1 = plt.bar(
    x - width/2, rf_vals, width,
    label="RandomForest",
    color=rf_color
)

bars2 = plt.bar(
    x + width/2, gbt_vals, width,
    label="GradientBoostedTree",
    color=gbt_color
)

# Labels & Title
plt.ylabel("Score", fontsize=13, fontweight="bold")
plt.title("Model Performance Comparison", fontsize=15, fontweight="bold")

plt.xticks(x, metrics, fontsize=12, fontweight="bold")
plt.ylim(0, 1.05)

plt.legend()

# ==========================================================
# VALUE LABELS ON BARS
# ==========================================================
for bar in list(bars1) + list(bars2):

    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 0.015,
        f"{height:.3f}",
        ha="center",
        fontsize=11,
        fontweight="bold"
    )

plt.tight_layout()
plt.show()

# COMMAND ----------

# DBTITLE 1,ROC CURVE
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# ==========================================================
# STYLE SETTINGS (IMPORTANT)
# ==========================================================
sns.set_style("whitegrid")
plt.rcParams["figure.facecolor"] = "white"

# ==========================================================
# DATA PREPARATION
# ==========================================================
pdf = best_predictions.select(
    "label",
    "probability"
).toPandas()

y_true = pdf["label"]
y_scores = pdf["probability"].apply(lambda x: float(x[1]))

# ==========================================================
# ROC CURVE
# ==========================================================
fpr, tpr, _ = roc_curve(y_true, y_scores)
roc_auc = auc(fpr, tpr)

# ==========================================================
# PRECISION-RECALL CURVE
# ==========================================================
precision, recall, _ = precision_recall_curve(y_true, y_scores)
avg_precision = average_precision_score(y_true, y_scores)

# ==========================================================
# PLOT SETUP
# ==========================================================
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# ==========================================================
# 🔵 ROC CURVE (ENHANCED)
# ==========================================================
axes[0].plot(
    fpr, tpr,
    color="#1f77b4",
    linewidth=3,
    label=f"AUC = {roc_auc:.3f}"
)

# Diagonal baseline
axes[0].plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=2)

# Fill area
axes[0].fill_between(fpr, tpr, alpha=0.2, color="#1f77b4")

axes[0].set_title(
    f"ROC Curve - {best_model_name}",
    fontsize=16,
    fontweight="bold"
)

axes[0].text(
    0.6, 0.2,
    f"AUC = {roc_auc:.4f}",
    fontsize=13,
    bbox=dict(facecolor="white", edgecolor="black")
)

axes[0].set_xlabel("False Positive Rate", fontsize=12)
axes[0].set_ylabel("True Positive Rate", fontsize=12)

axes[0].grid(True)
axes[0].legend(loc="lower right")

# ==========================================================
# 🟢 PRECISION-RECALL CURVE (ENHANCED)
# ==========================================================
axes[1].plot(
    recall, precision,
    color="#2ca02c",
    linewidth=3,
    label=f"AP = {avg_precision:.3f}"
)

# Fill area
axes[1].fill_between(recall, precision, alpha=0.2, color="#2ca02c")

axes[1].set_title(
    f"Precision-Recall Curve - {best_model_name}",
    fontsize=16,
    fontweight="bold"
)

axes[1].text(
    0.6, 0.2,
    f"AP = {avg_precision:.4f}",
    fontsize=13,
    bbox=dict(facecolor="white", edgecolor="black")
)

axes[1].set_xlabel("Recall", fontsize=12)
axes[1].set_ylabel("Precision", fontsize=12)

axes[1].grid(True)
axes[1].legend(loc="lower left")

# ==========================================================
# FINAL DISPLAY
# ==========================================================
plt.tight_layout()
plt.show()

# COMMAND ----------

# DBTITLE 1,FEATURE IMPORTANCE
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# SELECT BEST MODEL
# ==========================================================
if auc_gbt > auc_rf:
    best_model = model_gbt
    best_model_name = "GradientBoostedTree"
else:
    best_model = model_rf
    best_model_name = "RandomForest"

# ==========================================================
# EXTRACT FEATURE IMPORTANCE
# ==========================================================
final_stage = best_model.stages[-1]

if hasattr(final_stage, "featureImportances"):

    importances = final_stage.featureImportances.toArray()

    fi_df = pd.DataFrame({
        "Feature": feature_cols,
        "Importance": importances
    }).sort_values(by="Importance")

    display(fi_df)

    # ======================================================
    # PLOT (NO GRID CLEAN VERSION)
    # ======================================================
    plt.style.use("default")
    plt.figure(figsize=(10, 6))

    bars = plt.barh(
        fi_df["Feature"],
        fi_df["Importance"],
        color="#2F6DB3"
    )

    plt.xlabel("Importance Score", fontsize=12, fontweight="bold")
    plt.ylabel("Features", fontsize=12, fontweight="bold")

    plt.title(
        f"Feature Importance - {best_model_name}",
        fontsize=14,
        fontweight="bold"
    )

    # REMOVE GRID COMPLETELY
    ax = plt.gca()
    ax.grid(False)

    # VALUE LABELS
    max_val = fi_df["Importance"].max()

    for bar in bars:
        width = bar.get_width()

        plt.text(
            width + max_val * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.4f}",
            va="center",
            fontsize=10
        )

    plt.tight_layout()
    plt.show()

else:
    print("❌ Feature importance not available")

# COMMAND ----------

# DBTITLE 1,EXPORT SKLEARN MODEL
pdf = df.toPandas()

from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

# Encode categorical columns
le_type = LabelEncoder()
le_diff = LabelEncoder()

pdf["training_type"] = le_type.fit_transform(pdf["training_type"])
pdf["difficulty_level"] = le_diff.fit_transform(pdf["difficulty_level"])

# Target
pdf["target"] = pdf["training_effectiveness"].map({
    "YES": 1,
    "HIGH": 1,
    "EFFECTIVE": 1,
    "NO": 0,
    "LOW": 0,
    "INEFFECTIVE": 0
})

# Features & Label
X = pdf.drop(["training_effectiveness", "target", "label"], axis=1)
y = pdf["target"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model
model = GradientBoostingClassifier()
model.fit(X_train, y_train)

# Save artifacts
joblib.dump(model, "training_model.pkl")
joblib.dump(le_type, "type_encoder.pkl")
joblib.dump(le_diff, "difficulty_encoder.pkl")
joblib.dump(list(X.columns), "feature_order.pkl")

print("✅ Model saved for Streamlit")

# COMMAND ----------

# DBTITLE 1,REGISTER MODEL
if auc_gbt > auc_rf:
    best_run_id = run_id_gbt
    model_name = "gbt_model"
else:
    best_run_id = run_id_rf
    model_name = "random_forest_model"

model_uri = f"runs:/{best_run_id}/{model_name}"

mlflow.register_model(model_uri, "trainingeffectivenessmodel")

print("✅ Model Registered")