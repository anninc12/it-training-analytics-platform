# Databricks notebook source
# DBTITLE 1,Load Bronze Tables
from pyspark.sql.functions import col, upper, to_date, when, expr

bronze_user = spark.table("training_project.bronze_user_training")
bronze_training = spark.table("training_project.bronze_training_programs")
bronze_perf = spark.table("training_project.bronze_performance_feedback")

# COMMAND ----------

# DBTITLE 1,CLEAN USER DATA
silver_user = (
    bronze_user
    .dropDuplicates(["employee_id", "training_id"])
    .filter(col("employee_id").isNotNull() & col("training_id").isNotNull())

    # STRING CLEAN
    .withColumn("name", upper(col("name")))
    .withColumn("gender", upper(col("gender")))
    .withColumn("education_level", upper(col("education_level")))
    .withColumn("specialization", upper(col("specialization")))
    .withColumn("user_type", upper(col("user_type")))
    .withColumn("department", upper(col("department")))
    .withColumn("role", upper(col("role")))

    # SAFE CAST
    .withColumn("age", expr("try_cast(age as double)"))   # 👈 CHANGE
    .withColumn("experience_years", expr("try_cast(experience_years as double)"))

    # HANDLE NULLS INSTEAD OF FILTERING
    .fillna({"age": 30, "experience_years": 2})

    # CONVERT TO INT AFTER CLEAN
    .withColumn("age", col("age").cast("int"))
    .withColumn("experience_years", col("experience_years").cast("int"))

    # DATE FIX
    .withColumn("joining_date", to_date(col("joining_date"), "dd-MM-yyyy"))
    .withColumn("registration_date", to_date(col("registration_date"), "dd-MM-yyyy"))
)

# COMMAND ----------

# DBTITLE 1,SAVE USER TABLE
silver_user.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema","true") \
    .saveAsTable("training_project.silver_user_training")

# COMMAND ----------

# DBTITLE 1,CLEAN TRAINING PROGRAMS
silver_training = (
    bronze_training
    .dropDuplicates(["training_id"])
    .filter(col("training_id").isNotNull())

    .withColumn("training_name", upper(col("training_name")))
    .withColumn("training_type", upper(col("training_type")))
    .withColumn("difficulty_level", upper(col("difficulty_level")))
    .withColumn("trainer_name", upper(col("trainer_name")))

    .withColumn("duration_days", expr("try_cast(duration_days as double)"))

    # HANDLE NULL
    .fillna({"duration_days": 5})

    .withColumn("duration_days", col("duration_days").cast("int"))

    .withColumn("start_date", to_date(col("start_date"), "dd-MM-yyyy"))
    .withColumn("end_date", to_date(col("end_date"), "dd-MM-yyyy"))
)

# COMMAND ----------

# DBTITLE 1,SAVE TRAINING TABLE
silver_training.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema","true") \
    .saveAsTable("training_project.silver_training_programs")

# COMMAND ----------

# DBTITLE 1,CLEAN PERFORMANCE DATA
from pyspark.sql.functions import regexp_replace

silver_perf = (
    bronze_perf
    .dropDuplicates(["performance_id"])
    .filter(col("employee_id").isNotNull() & col("training_id").isNotNull())

    # STRING CLEAN
    .withColumn("skill_level_before", upper(col("skill_level_before")))
    .withColumn("skill_level_after", upper(col("skill_level_after")))
    .withColumn("completion_status", upper(col("completion_status")))
    .withColumn("project_complexity_before", upper(col("project_complexity_before")))
    .withColumn("project_complexity_after", upper(col("project_complexity_after")))
    .withColumn("training_effectiveness", upper(col("training_effectiveness")))

    # ✅ CLEAN BEFORE CAST (IMPORTANT FIX)
    .withColumn("confidence_level_before", regexp_replace(col("confidence_level_before"), ",", ""))
    .withColumn("confidence_level_after", regexp_replace(col("confidence_level_after"), ",", ""))
    .withColumn("attendance_percentage", regexp_replace(col("attendance_percentage"), ",", ""))

    .withColumn("tasks_completed_before", regexp_replace(col("tasks_completed_before"), ",", ""))
    .withColumn("tasks_completed_after", regexp_replace(col("tasks_completed_after"), ",", ""))

    .withColumn("quality_score_before", regexp_replace(col("quality_score_before"), ",", ""))
    .withColumn("quality_score_after", regexp_replace(col("quality_score_after"), ",", ""))

    .withColumn("error_rate_before", regexp_replace(col("error_rate_before"), ",", ""))
    .withColumn("error_rate_after", regexp_replace(col("error_rate_after"), ",", ""))

    .withColumn("satisfaction_score", regexp_replace(col("satisfaction_score"), ",", ""))

    # ✅ CAST (SAFE)
    .withColumn("pre_test_score", expr("try_cast(pre_test_score as double)"))
    .withColumn("post_test_score", expr("try_cast(post_test_score as double)"))

    .withColumn("confidence_level_before", expr("try_cast(confidence_level_before as double)"))
    .withColumn("confidence_level_after", expr("try_cast(confidence_level_after as double)"))
    .withColumn("attendance_percentage", expr("try_cast(attendance_percentage as double)"))

    .withColumn("tasks_completed_before", expr("try_cast(tasks_completed_before as double)"))
    .withColumn("tasks_completed_after", expr("try_cast(tasks_completed_after as double)"))

    .withColumn("avg_task_time_before", expr("try_cast(avg_task_time_before as double)"))
    .withColumn("avg_task_time_after", expr("try_cast(avg_task_time_after as double)"))

    .withColumn("quality_score_before", expr("try_cast(quality_score_before as double)"))
    .withColumn("quality_score_after", expr("try_cast(quality_score_after as double)"))

    .withColumn("error_rate_before", expr("try_cast(error_rate_before as double)"))
    .withColumn("error_rate_after", expr("try_cast(error_rate_after as double)"))

    .withColumn("satisfaction_score", expr("try_cast(satisfaction_score as double)"))

    # ✅ ONLY FILL CRITICAL FIELDS
    .fillna({
        "pre_test_score": 50,
        "post_test_score": 60
    })

    # FINAL CAST TO INT
    .withColumn("pre_test_score", col("pre_test_score").cast("int"))
    .withColumn("post_test_score", col("post_test_score").cast("int"))

    # DATE
    .withColumn("assessment_date", to_date(col("assessment_date"), "dd-MM-yyyy"))
    .withColumn("feedback_date", to_date(col("feedback_date"), "dd-MM-yyyy"))
)

# COMMAND ----------

# DBTITLE 1,ADD DERIVED COLUMNS
silver_perf = (
    silver_perf
    
    # SCORE IMPROVEMENT
    .withColumn("score_improvement", col("post_test_score") - col("pre_test_score"))
    
    # CONFIDENCE IMPROVEMENT
    .withColumn("confidence_improvement", col("confidence_level_after") - col("confidence_level_before"))
    
    # PRODUCTIVITY GAIN
    .withColumn("productivity_gain", col("tasks_completed_after") - col("tasks_completed_before"))
    
    # ERROR REDUCTION
    .withColumn("error_reduction", col("error_rate_before") - col("error_rate_after"))
    
    # EFFICIENCY IMPROVEMENT
    .withColumn("time_saved", col("avg_task_time_before") - col("avg_task_time_after"))
    
    # TRAINING SUCCESS FLAG
    .withColumn(
        "is_successful_training",
        when(
            (col("score_improvement") > 10) &
            (col("satisfaction_score") >= 4) &
            (col("completion_status") == "COMPLETED"),
            1
        ).otherwise(0)
    )
)

# COMMAND ----------

# DBTITLE 1,SAVE PERFORMANCE TABLE
silver_perf.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema","true") \
    .saveAsTable("training_project.silver_performance_feedback")

# COMMAND ----------

# DBTITLE 1,FINAL JOINED DATASET
from pyspark.sql.functions import regexp_extract, concat, lit, lpad, col

# --- USER KEYS ---
silver_user_k = silver_user.withColumn(
    "emp_num", regexp_extract(col("employee_id"), r"(\d+)", 1)
).withColumn(
    "employee_id_std", concat(lit("EMP"), lpad(col("emp_num"), 4, "0"))
).withColumn(
    "train_num", regexp_extract(col("training_id"), r"(\d+)", 1)
).withColumn(
    "training_id_std", concat(lit("TR"), lpad(col("train_num"), 3, "0"))
)

# --- PERF KEYS ---
silver_perf_k = silver_perf.withColumn(
    "emp_num", regexp_extract(col("employee_id"), r"(\d+)", 1)
).withColumn(
    "employee_id_std", concat(lit("EMP"), lpad(col("emp_num"), 4, "0"))
).withColumn(
    "train_num", regexp_extract(col("training_id"), r"(\d+)", 1)
).withColumn(
    "training_id_std", concat(lit("TR"), lpad(col("train_num"), 3, "0"))
)

# --- TRAINING KEYS ---
silver_training_k = silver_training.withColumn(
    "train_num", regexp_extract(col("training_id"), r"(\d+)", 1)
).withColumn(
    "training_id_std", concat(lit("TR"), lpad(col("train_num"), 3, "0"))
)

# --- SELECT REQUIRED COLUMNS ---
silver_user_k = silver_user_k.select(
    "employee_id_std", "training_id_std",
    "name", "age", "gender", "education_level",
    "specialization", "user_type", "college_name",
    "joining_date", "experience_years", "department", "role",
    "registration_date"
)

silver_perf_k = silver_perf_k.select(
    "employee_id_std",
    "training_id_std",
    "pre_test_score",
    "post_test_score",
    "score_improvement",
    "confidence_improvement",
    "skill_level_before",
    "confidence_level_before",
    "skill_level_after",
    "confidence_level_after",
    "attendance_percentage",
    "completion_status",
    "tasks_completed_before",
    "tasks_completed_after",
    "avg_task_time_before",
    "avg_task_time_after",
    "quality_score_before",
    "quality_score_after",
    "error_rate_before",
    "error_rate_after",
    "project_complexity_before",
    "project_complexity_after",
    "productivity_gain",
    "time_saved",
    "error_reduction",
    "satisfaction_score",
    "feedback_comments",
    "training_effectiveness",
    "is_successful_training",
    "assessment_date",
    "feedback_date"
)

silver_training_k = silver_training_k.select(
    "training_id_std",
    "training_name", "training_type",
    "difficulty_level", "duration_days",
    "trainer_name", "start_date", "end_date"
)

# 🔥🔥 IMPORTANT FIX: REMOVE DUPLICATES BEFORE JOIN
silver_user_k = silver_user_k.dropDuplicates(["employee_id_std", "training_id_std"])
silver_perf_k = silver_perf_k.dropDuplicates(["employee_id_std", "training_id_std"])
silver_training_k = silver_training_k.dropDuplicates(["training_id_std"])

# --- FINAL JOIN ---
silver_final = (
    silver_perf_k
    .join(silver_user_k, ["employee_id_std", "training_id_std"], "inner")
    .join(silver_training_k, "training_id_std", "inner")
)

# --- DEBUG ---
print("Perf:", silver_perf_k.count())
print("User:", silver_user_k.count())
print("Training:", silver_training_k.count())
print("Final:", silver_final.count())

# COMMAND ----------

# DBTITLE 1,SAVE FINAL SILVER TABLE
silver_final.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema","true") \
    .saveAsTable("training_project.silver_final_dataset")

# COMMAND ----------

print(silver_perf.columns)

# COMMAND ----------

# DBTITLE 1,VERIFY
# MAGIC %sql
# MAGIC SHOW TABLES IN training_project;

# COMMAND ----------

# Read Silver tables
silver_user = spark.table("training_project.silver_user_training")
silver_training = spark.table("training_project.silver_training_programs")
silver_perf = spark.table("training_project.silver_performance_feedback")
silver_final = spark.table("training_project.silver_final_dataset")

# Print counts
print("Silver User Training Count:", silver_user.count())
print("Silver Training Programs Count:", silver_training.count())
print("Silver Performance Feedback Count:", silver_perf.count())
print("Silver Final Dataset Count:", silver_final.count())