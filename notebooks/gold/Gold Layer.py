# Databricks notebook source
# DBTITLE 1,LOAD FINAL SILVER DATA
from pyspark.sql.functions import *

silver_final = spark.table("training_project.silver_final_dataset")

# COMMAND ----------

# DBTITLE 1,TRAINING EFFECTIVENESS
gold_training_effectiveness = (
    silver_final
    .groupBy("training_id_std", "training_name", "user_type")
    .agg(
        count("*").alias("total_participants"),
        round(avg(coalesce(col("score_improvement"), lit(0))), 2).alias("avg_improvement"),
        round(avg(coalesce(col("satisfaction_score"), lit(0))), 2).alias("avg_satisfaction"),
        round(avg(when(col("completion_status") == "COMPLETED", 1).otherwise(0)), 2).alias("completion_rate")
    )
    .withColumn(
        "effectiveness_score",
        round(
            (col("avg_improvement") * 0.5) +
            (col("avg_satisfaction") * 0.3) +
            (col("completion_rate") * 100 * 0.2), 2
        )
    )
)

gold_training_effectiveness.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_training_effectiveness")

# COMMAND ----------

# DBTITLE 1,TRAINER PERFORMANCE
gold_trainer_performance = (
    silver_final
    .groupBy("trainer_name")
    .agg(
        round(avg("score_improvement"), 2).alias("avg_improvement"),
        round(avg("satisfaction_score"), 2).alias("avg_satisfaction"),
        count("*").alias("total_trainings")
    )
    .orderBy(desc("avg_improvement"))
)

gold_trainer_performance.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_trainer_performance")

# COMMAND ----------

# DBTITLE 1,TECH vs SOFT SKILLS
gold_training_type = (
    silver_final
    .groupBy("training_type")
    .agg(
        round(avg("score_improvement"), 2).alias("avg_improvement"),
        round(avg("satisfaction_score"), 2).alias("avg_satisfaction"),
        round(avg("is_successful_training"), 2).alias("success_rate")
    )
)

gold_training_type.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_training_type_analysis")

# COMMAND ----------

# DBTITLE 1,DROPOUT ANALYSIS
gold_dropout = (
    silver_final
    .groupBy("completion_status", "difficulty_level")
    .agg(
        count("*").alias("user_count"),
        round(avg("attendance_percentage"), 2).alias("avg_attendance")
    )
)

gold_dropout.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_dropout_analysis")

# COMMAND ----------

# DBTITLE 1,SKILL IMPROVEMENT DISTRIBUTION
gold_skill_distribution = (
    silver_final
    .withColumn(
        "improvement_category",
        when(col("score_improvement") > 20, "HIGH")
        .when(col("score_improvement") > 10, "MEDIUM")
        .otherwise("LOW")
    )
    .groupBy("improvement_category")
    .agg(count("*").alias("user_count"))
)

gold_skill_distribution.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_skill_distribution")

# COMMAND ----------

# DBTITLE 1,PRODUCTIVITY IMPACT
gold_productivity = (
    silver_final
    .agg(
        round(avg("productivity_gain"), 2).alias("avg_task_improvement"),
        round(avg("time_saved"), 2).alias("avg_time_saved"),
        round(avg("error_reduction"), 2).alias("avg_error_reduction")
    )
)

gold_productivity.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_productivity_impact")

# COMMAND ----------

# DBTITLE 1,HIGH RISK TRAININGS
gold_risk_training = (
    silver_final
    .groupBy("training_id_std", "training_name")
    .agg(
        avg("score_improvement").alias("avg_improvement"),
        avg("satisfaction_score").alias("avg_satisfaction"),
        avg(when(col("completion_status") == "DROPPED", 1).otherwise(0)).alias("dropout_rate")
    )
    .fillna(0)
    .withColumn(
        "risk_score",
        (10 - col("avg_improvement")) +
        (5 - col("avg_satisfaction")) +
        (col("dropout_rate") * 10)
    )
    .withColumn(
        "risk_level",
        when(col("risk_score") > 10, "HIGH")
        .when(col("risk_score") > 5, "MEDIUM")
        .otherwise("LOW")
    )
)

gold_risk_training.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_high_risk_training")

# COMMAND ----------

# DBTITLE 1,EMPLOYEE SEGMENT ANALYSIS
gold_user_segment = (
    silver_final
    .groupBy("user_type")
    .agg(
        round(avg("score_improvement"), 2).alias("avg_improvement"),
        round(avg("productivity_gain"), 2).alias("avg_productivity_gain"),
        round(avg("confidence_improvement"), 2).alias("avg_confidence_gain")
    )
)

gold_user_segment.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_user_segment_analysis")

# COMMAND ----------

# DBTITLE 1,FRESHER GAP ANALYSIS
gold_fresher_gap = (
    silver_final
    .filter(col("user_type") == "FRESHER")
    .groupBy("education_level")
    .agg(
        round(avg("pre_test_score"), 2).alias("avg_pre_score"),
        round(avg("post_test_score"), 2).alias("avg_post_score"),
        round(avg("score_improvement"), 2).alias("avg_gap_reduction")
    )
)

gold_fresher_gap.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_academic_vs_industry_gap")

# COMMAND ----------

# DBTITLE 1,ML DATASET
gold_ml = silver_final.select(
    "age",
    "experience_years",
    "training_type",
    "difficulty_level",
    "duration_days",
    "pre_test_score",
    "post_test_score",
    "attendance_percentage",
    "satisfaction_score",
    "score_improvement",
    "productivity_gain",
    "training_effectiveness"
).dropna(subset=["training_effectiveness"])

gold_ml.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("training_project.gold_ml_features")

# COMMAND ----------

# DBTITLE 1,VERIFY
# MAGIC %sql
# MAGIC SHOW TABLES IN training_project;

# COMMAND ----------

print("Gold Training Effectiveness:", spark.table("training_project.gold_training_effectiveness").count())
print("Gold Trainer Performance:", spark.table("training_project.gold_trainer_performance").count())
print("Gold Training Type:", spark.table("training_project.gold_training_type_analysis").count())
print("Gold Dropout:", spark.table("training_project.gold_dropout_analysis").count())
print("Gold Skill Distribution:", spark.table("training_project.gold_skill_distribution").count())
print("Gold Productivity:", spark.table("training_project.gold_productivity_impact").count())
print("Gold Risk:", spark.table("training_project.gold_high_risk_training").count())
print("Gold User Segment:", spark.table("training_project.gold_user_segment_analysis").count())
print("Gold Fresher Gap:", spark.table("training_project.gold_academic_vs_industry_gap").count())
print("Gold ML Features:", spark.table("training_project.gold_ml_features").count())