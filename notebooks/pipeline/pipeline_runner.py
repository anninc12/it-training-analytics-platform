# Databricks notebook source
# DBTITLE 1,Bronze Function
def run_bronze():
    from pyspark.sql.functions import current_timestamp, col
    import glob
    import os

    base_path = "/Volumes/workspace/training_project/l&d_datas/new_data"

    # ✅ Always pick the MOST RECENTLY MODIFIED file per type
    def get_latest_file(pattern):
        files = glob.glob(pattern)
        if not files:
            return []
        latest = max(files, key=os.path.getmtime)
        print(f"  Selected: {latest}")
        return [latest]

    user_training_files     = get_latest_file(os.path.join(base_path, "User_Training_Registration*.csv"))
    training_programs_files = get_latest_file(os.path.join(base_path, "Training_Programs*.csv"))
    feedback_files          = get_latest_file(os.path.join(base_path, "Training_Performance_Feedback*.csv"))

    print("User Training files    :", user_training_files)
    print("Training Program files :", training_programs_files)
    print("Feedback files         :", feedback_files)

    if not user_training_files:
        raise Exception("❌ No User_Training_Registration*.csv found.")
    if not training_programs_files:
        raise Exception("❌ No Training_Programs*.csv found.")
    if not feedback_files:
        raise Exception("❌ No Training_Performance_Feedback*.csv found.")

    # ── USER TRAINING ──────────────────────────────────────
    df_user_training = spark.read.format("csv") \
        .option("header", "true") \
        .option("inferSchema", "false") \
        .option("mode", "PERMISSIVE") \
        .load(user_training_files) \
        .withColumn("ingestion_time", current_timestamp()) \
        .withColumn("source_file", col("_metadata.file_path"))

    # ✅ Append new data, avoid re-adding same file
    existing_files = []
    try:
        existing_files = [r[0] for r in spark.sql(
            "SELECT DISTINCT source_file FROM training_project.bronze_user_training"
        ).collect()]
    except:
        pass

    df_user_training_new = df_user_training.filter(
        ~col("source_file").isin(existing_files)
    )
    if df_user_training_new.count() > 0:
        df_user_training_new.write.format("delta") \
            .mode("append") \
            .saveAsTable("training_project.bronze_user_training")
        print(f"✅ Appended {df_user_training_new.count()} new User Training rows")
    else:
        print("⏭ No new User Training rows to append")
    # ── TRAINING PROGRAMS ──────────────────────────────────
    df_training_programs = spark.read.format("csv") \
        .option("header", "true") \
        .option("inferSchema", "false") \
        .option("mode", "PERMISSIVE") \
        .load(training_programs_files) \
        .withColumn("ingestion_time", current_timestamp()) \
        .withColumn("source_file", col("_metadata.file_path"))

    existing_files_tp = []
    try:
        existing_files_tp = [r[0] for r in spark.sql(
            "SELECT DISTINCT source_file FROM training_project.bronze_training_programs"
        ).collect()]
    except:
        pass

    df_training_programs_new = df_training_programs.filter(
        ~col("source_file").isin(existing_files_tp)
    )
    if df_training_programs_new.count() > 0:
        df_training_programs_new.write.format("delta") \
            .mode("append") \
            .saveAsTable("training_project.bronze_training_programs")
        print(f"✅ Appended {df_training_programs_new.count()} new Training Program rows")
    else:
        print("⏭ No new Training Program rows to append")

    # ── PERFORMANCE FEEDBACK ───────────────────────────────
    df_performance_feedback = spark.read.format("csv") \
        .option("header", "true") \
        .option("inferSchema", "false") \
        .option("mode", "PERMISSIVE") \
        .load(feedback_files) \
        .withColumn("ingestion_time", current_timestamp()) \
        .withColumn("source_file", col("_metadata.file_path"))

    existing_files_pf = []
    try:
        existing_files_pf = [r[0] for r in spark.sql(
            "SELECT DISTINCT source_file FROM training_project.bronze_performance_feedback"
        ).collect()]
    except:
        pass

    df_performance_feedback_new = df_performance_feedback.filter(
        ~col("source_file").isin(existing_files_pf)
    )
    if df_performance_feedback_new.count() > 0:
        df_performance_feedback_new.write.format("delta") \
            .mode("append") \
            .saveAsTable("training_project.bronze_performance_feedback")
        print(f"✅ Appended {df_performance_feedback_new.count()} new Feedback rows")
    else:
        print("⏭ No new Feedback rows to append")

    # ── VALIDATION ─────────────────────────────────────────
    print("Bronze User Training Count    :", spark.table("training_project.bronze_user_training").count())
    print("Bronze Training Programs Count:", spark.table("training_project.bronze_training_programs").count())
    print("Bronze Performance Feedback   :", spark.table("training_project.bronze_performance_feedback").count())
    print("✅ Bronze Completed")

# COMMAND ----------

# DBTITLE 1,SILVER FUNCTION
# ============================================================
# 🔹 SILVER FUNCTION
# ============================================================
 
def run_silver():
 
    from pyspark.sql.functions import (
        col, upper, to_date, when, expr,
        regexp_replace, regexp_extract, concat, lit, lpad
    )
 
    # ── READ BRONZE ────────────────────────────────────────
    bronze_user = spark.table("training_project.bronze_user_training")
    bronze_training = spark.table("training_project.bronze_training_programs")
    bronze_perf = spark.table("training_project.bronze_performance_feedback")

    # Read existing silver tables if exist
    try:
        old_silver_user = spark.table("training_project.silver_user_training")
        processed_user_ids = old_silver_user.select("employee_id", "training_id")
        bronze_user = bronze_user.join(
            processed_user_ids,
            ["employee_id", "training_id"],
            "left_anti"
        )
    except:
        pass

    try:
        old_silver_training = spark.table("training_project.silver_training_programs")
        processed_training_ids = old_silver_training.select("training_id")
        bronze_training = bronze_training.join(
            processed_training_ids,
            ["training_id"],
            "left_anti"
        )
    except:
        pass

    try:
        old_silver_perf = spark.table("training_project.silver_performance_feedback")
        # ✅ Check if performance_id exists before joining
        if "performance_id" in bronze_perf.columns and "performance_id" in old_silver_perf.columns:
            processed_perf_ids = old_silver_perf.select("performance_id")
            bronze_perf = bronze_perf.join(
                processed_perf_ids,
                ["performance_id"],
                "left_anti"
            )
        else:
            print("⚠ performance_id not found — skipping dedup filter for bronze_perf")
    except Exception as e:
        print(f"⚠ Silver perf dedup error: {e}")
        pass
    # ── SILVER USER ────────────────────────────────────────
    silver_user = (
        bronze_user
        .dropDuplicates(["employee_id", "training_id"])
        .filter(col("employee_id").isNotNull() & col("training_id").isNotNull())
 
        .withColumn("name",            upper(col("name")))
        .withColumn("gender",          upper(col("gender")))
        .withColumn("education_level", upper(col("education_level")))
        .withColumn("specialization",  upper(col("specialization")))
        .withColumn("user_type",       upper(col("user_type")))
        .withColumn("department",      upper(col("department")))
        .withColumn("role",            upper(col("role")))
 
        .withColumn("age",              expr("try_cast(age as double)"))
        .withColumn("experience_years", expr("try_cast(experience_years as double)"))
 
        .fillna({"age": 30, "experience_years": 2})
 
        .withColumn("age",              col("age").cast("int"))
        .withColumn("experience_years", col("experience_years").cast("int"))
 
        .withColumn("joining_date",     to_date(col("joining_date"),     "dd-MM-yyyy"))
        .withColumn("registration_date",to_date(col("registration_date"),"dd-MM-yyyy"))
    )
 
    silver_user.write.format("delta") \
        .mode("append") \
        .option("overwriteSchema", "true") \
        .saveAsTable("training_project.silver_user_training")
 
    # ── SILVER TRAINING ────────────────────────────────────
    silver_training = (
        bronze_training
        .dropDuplicates(["training_id"])
        .filter(col("training_id").isNotNull())
 
        .withColumn("training_name",   upper(col("training_name")))
        .withColumn("training_type",   upper(col("training_type")))
        .withColumn("difficulty_level",upper(col("difficulty_level")))
        .withColumn("trainer_name",    upper(col("trainer_name")))
 
        .withColumn("duration_days", expr("try_cast(duration_days as double)"))
        .fillna({"duration_days": 5})
        .withColumn("duration_days", col("duration_days").cast("int"))
 
        .withColumn("start_date", to_date(col("start_date"), "dd-MM-yyyy"))
        .withColumn("end_date",   to_date(col("end_date"),   "dd-MM-yyyy"))
    )
 
    silver_training.write.format("delta") \
        .mode("append")\
        .option("overwriteSchema", "true") \
        .saveAsTable("training_project.silver_training_programs")
 
    # ── SILVER PERFORMANCE ─────────────────────────────────
    silver_perf = (
        bronze_perf
        .dropDuplicates(["performance_id"])
        .filter(col("employee_id").isNotNull() & col("training_id").isNotNull())
 
        .withColumn("skill_level_before",          upper(col("skill_level_before")))
        .withColumn("skill_level_after",           upper(col("skill_level_after")))
        .withColumn("completion_status",           upper(col("completion_status")))
        .withColumn("project_complexity_before",   upper(col("project_complexity_before")))
        .withColumn("project_complexity_after",    upper(col("project_complexity_after")))
        .withColumn("training_effectiveness",      upper(col("training_effectiveness")))
 
        # Clean commas before cast
        .withColumn("confidence_level_before",  regexp_replace(col("confidence_level_before"),  ",", ""))
        .withColumn("confidence_level_after",   regexp_replace(col("confidence_level_after"),   ",", ""))
        .withColumn("attendance_percentage",    regexp_replace(col("attendance_percentage"),    ",", ""))
        .withColumn("tasks_completed_before",   regexp_replace(col("tasks_completed_before"),   ",", ""))
        .withColumn("tasks_completed_after",    regexp_replace(col("tasks_completed_after"),    ",", ""))
        .withColumn("quality_score_before",     regexp_replace(col("quality_score_before"),     ",", ""))
        .withColumn("quality_score_after",      regexp_replace(col("quality_score_after"),      ",", ""))
        .withColumn("error_rate_before",        regexp_replace(col("error_rate_before"),        ",", ""))
        .withColumn("error_rate_after",         regexp_replace(col("error_rate_after"),         ",", ""))
        .withColumn("satisfaction_score",       regexp_replace(col("satisfaction_score"),       ",", ""))
 
        # Safe cast
        .withColumn("pre_test_score",           expr("try_cast(pre_test_score as double)"))
        .withColumn("post_test_score",          expr("try_cast(post_test_score as double)"))
        .withColumn("confidence_level_before",  expr("try_cast(confidence_level_before as double)"))
        .withColumn("confidence_level_after",   expr("try_cast(confidence_level_after as double)"))
        .withColumn("attendance_percentage",    expr("try_cast(attendance_percentage as double)"))
        .withColumn("tasks_completed_before",   expr("try_cast(tasks_completed_before as double)"))
        .withColumn("tasks_completed_after",    expr("try_cast(tasks_completed_after as double)"))
        .withColumn("avg_task_time_before",     expr("try_cast(avg_task_time_before as double)"))
        .withColumn("avg_task_time_after",      expr("try_cast(avg_task_time_after as double)"))
        .withColumn("quality_score_before",     expr("try_cast(quality_score_before as double)"))
        .withColumn("quality_score_after",      expr("try_cast(quality_score_after as double)"))
        .withColumn("error_rate_before",        expr("try_cast(error_rate_before as double)"))
        .withColumn("error_rate_after",         expr("try_cast(error_rate_after as double)"))
        .withColumn("satisfaction_score",       expr("try_cast(satisfaction_score as double)"))
 
        .fillna({"pre_test_score": 50, "post_test_score": 60})
 
        .withColumn("pre_test_score",  col("pre_test_score").cast("int"))
        .withColumn("post_test_score", col("post_test_score").cast("int"))
 
        .withColumn("assessment_date", to_date(col("assessment_date"), "dd-MM-yyyy"))
        .withColumn("feedback_date",   to_date(col("feedback_date"),   "dd-MM-yyyy"))
    )
 
    # Derived columns
    silver_perf = (
        silver_perf
        .withColumn("score_improvement",    col("post_test_score") - col("pre_test_score"))
        .withColumn("confidence_improvement",col("confidence_level_after") - col("confidence_level_before"))
        .withColumn("productivity_gain",    col("tasks_completed_after") - col("tasks_completed_before"))
        .withColumn("error_reduction",      col("error_rate_before") - col("error_rate_after"))
        .withColumn("time_saved",           col("avg_task_time_before") - col("avg_task_time_after"))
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
 
    silver_perf.write.format("delta") \
        .mode("append")\
        .option("overwriteSchema", "true") \
        .saveAsTable("training_project.silver_performance_feedback")
 
    # ── KEY STANDARDISATION & FINAL JOIN ──────────────────
    silver_user_k = silver_user \
        .withColumn("emp_num",          regexp_extract(col("employee_id"), r"(\d+)", 1)) \
        .withColumn("employee_id_std",  concat(lit("EMP"), lpad(col("emp_num"), 4, "0"))) \
        .withColumn("train_num",        regexp_extract(col("training_id"),  r"(\d+)", 1)) \
        .withColumn("training_id_std",  concat(lit("TR"),  lpad(col("train_num"), 3, "0")))
 
    silver_perf_k = silver_perf \
        .withColumn("emp_num",          regexp_extract(col("employee_id"), r"(\d+)", 1)) \
        .withColumn("employee_id_std",  concat(lit("EMP"), lpad(col("emp_num"), 4, "0"))) \
        .withColumn("train_num",        regexp_extract(col("training_id"),  r"(\d+)", 1)) \
        .withColumn("training_id_std",  concat(lit("TR"),  lpad(col("train_num"), 3, "0")))
 
    silver_training_k = silver_training \
        .withColumn("train_num",        regexp_extract(col("training_id"),  r"(\d+)", 1)) \
        .withColumn("training_id_std",  concat(lit("TR"),  lpad(col("train_num"), 3, "0")))
 
    silver_user_k = silver_user_k.select(
        "employee_id_std", "training_id_std",
        "name", "age", "gender", "education_level",
        "specialization", "user_type", "college_name",
        "joining_date", "experience_years", "department", "role",
        "registration_date"
    )
 
    silver_perf_k = silver_perf_k.select(
        "employee_id_std", "training_id_std",
        "pre_test_score", "post_test_score", "score_improvement",
        "confidence_improvement", "skill_level_before",
        "confidence_level_before", "skill_level_after",
        "confidence_level_after", "attendance_percentage",
        "completion_status", "tasks_completed_before",
        "tasks_completed_after", "avg_task_time_before",
        "avg_task_time_after", "quality_score_before",
        "quality_score_after", "error_rate_before",
        "error_rate_after", "project_complexity_before",
        "project_complexity_after", "productivity_gain",
        "time_saved", "error_reduction", "satisfaction_score",
        "feedback_comments", "training_effectiveness",
        "is_successful_training", "assessment_date", "feedback_date"
    )
 
    silver_training_k = silver_training_k.select(
        "training_id_std",
        "training_name", "training_type",
        "difficulty_level", "duration_days",
        "trainer_name", "start_date", "end_date"
    )
 
    silver_user_k = silver_user_k.dropDuplicates(["employee_id_std", "training_id_std"])
    silver_perf_k = silver_perf_k.dropDuplicates(["employee_id_std", "training_id_std"])
    silver_training_k = silver_training_k.dropDuplicates(["training_id_std"])

    # =========================================================
    # DEBUG: CHECK STANDARDIZED IDS
    # =========================================================
    print("----- DEBUG ID CHECK -----")

    print("silver_user_k count:", silver_user_k.count())
    print("silver_perf_k count:", silver_perf_k.count())
    print("silver_training_k count:", silver_training_k.count())

    print("USER IDs SAMPLE:")
    silver_user_k.select("employee_id_std","training_id_std").show(20, False)

    print("PERFORMANCE IDs SAMPLE:")
    silver_perf_k.select("employee_id_std","training_id_std").show(20, False)

    print("TRAINING IDs SAMPLE:")
    silver_training_k.select("training_id_std").show(20, False)

    # =========================================================
    # FINAL JOIN (CHANGED INNER → LEFT)
    # =========================================================
    silver_final = (
        silver_perf_k
        .join(silver_user_k, ["employee_id_std", "training_id_std"], "left")
        .join(silver_training_k, "training_id_std", "left")
    )

    # ✅ DEBUG: Check new rows count before appending
    new_rows_count = silver_final.count()
    print(f"New silver_final rows to append: {new_rows_count}")

    if new_rows_count > 0:
        silver_final.write.format("delta") \
            .mode("append")\
            .option("overwriteSchema", "true") \
            .saveAsTable("training_project.silver_final_dataset")
        print(f"Appended {new_rows_count} rows to silver_final_dataset")
    else:
        print("No new rows to append to silver_final_dataset — Gold will NOT change")
 
    # ── VALIDATION ─────────────────────────────────────────
    print("Silver User Training Count   :", spark.table("training_project.silver_user_training").count())
    print("Silver Training Programs     :", spark.table("training_project.silver_training_programs").count())
    print("Silver Performance Feedback  :", spark.table("training_project.silver_performance_feedback").count())
    print("Silver Final Dataset Count   :", spark.table("training_project.silver_final_dataset").count())
    print("Silver Completed")

# COMMAND ----------

# DBTITLE 1,GOLD FUNCTION
# ============================================================
# 🔹 GOLD FUNCTION
# ============================================================

def run_gold():

    from pyspark.sql.functions import (
        col, count, avg, round, when, coalesce,
        lit, desc, current_timestamp
    )

    # ✅ Read ALL silver data for complete aggregation (not just new rows)
    silver_final = (
        spark.table("training_project.silver_performance_feedback")
        .join(
            spark.table("training_project.silver_user_training"),
            ["employee_id", "training_id"],
            "left"
        )
        .join(
            spark.table("training_project.silver_training_programs"),
            ["training_id"],
            "left"
        )
    )

    from pyspark.sql.functions import regexp_extract, concat, lit, lpad

    silver_final = silver_final \
        .withColumn("emp_num", regexp_extract(col("employee_id"), r"(\d+)", 1)) \
        .withColumn("employee_id_std", concat(lit("EMP"), lpad(col("emp_num"), 4, "0"))) \
        .withColumn("train_num", regexp_extract(col("training_id"), r"(\d+)", 1)) \
        .withColumn("training_id_std", concat(lit("TR"), lpad(col("train_num"), 3, "0"))) \
        .withColumn("training_name", col("training_name")) \
        .withColumn("training_type", col("training_type")) \
        .withColumn("difficulty_level", col("difficulty_level")) \
        .withColumn("trainer_name", col("trainer_name")) \
        .withColumn("duration_days", col("duration_days"))

    print(f"Total rows for Gold aggregation: {silver_final.count()}")

    # =========================================================
    # CREATE ONE SNAPSHOT TIME FOR ENTIRE PIPELINE RUN
    # =========================================================
    snapshot_time = str(
        spark.sql("SELECT current_timestamp()").collect()[0][0]
    )[:19]

    # ── TRAINING EFFECTIVENESS ─────────────────────────────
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

    gold_training_effectiveness.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_effectiveness_snapshots")

    # ── TRAINER PERFORMANCE ────────────────────────────────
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

    gold_trainer_performance.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_trainer_performance_snapshots")

    # ── TRAINING TYPE ANALYSIS ─────────────────────────────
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

    gold_training_type.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_training_type_analysis_snapshots")

    # ── DROPOUT ANALYSIS ───────────────────────────────────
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

    gold_dropout.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_dropout_analysis_snapshots")

    # ── SKILL DISTRIBUTION ─────────────────────────────────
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

    gold_skill_distribution.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_skill_distribution_snapshots")

    # ── PRODUCTIVITY IMPACT ────────────────────────────────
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

    gold_productivity.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_productivity_impact_snapshots")

    # ── HIGH RISK TRAINING ─────────────────────────────────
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

    gold_risk_training.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_high_risk_training_snapshots")

    # ── USER SEGMENT ANALYSIS ──────────────────────────────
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

    gold_user_segment.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_user_segment_analysis_snapshots")

    # ── ACADEMIC VS INDUSTRY GAP ───────────────────────────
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

    gold_fresher_gap.withColumn("snapshot_time", lit(snapshot_time)) \
        .write.format("delta").mode("append") \
        .saveAsTable("training_project.gold_academic_vs_industry_gap_snapshots")

    # ── ML FEATURES ────────────────────────────────────────
    gold_ml = silver_final.select(
        "age", "experience_years", "training_type",
        "difficulty_level", "duration_days",
        "pre_test_score", "post_test_score",
        "attendance_percentage", "satisfaction_score",
        "score_improvement", "productivity_gain",
        "training_effectiveness"
    ).dropna(subset=["training_effectiveness"])

    gold_ml.write.format("delta") \
        .mode("overwrite") \
        .saveAsTable("training_project.gold_ml_features")

    # ── VALIDATION ─────────────────────────────────────────
    print("✅ Snapshot saved:", snapshot_time)
    print("✅ Gold Completed")

# COMMAND ----------

# DBTITLE 1,ML FUNCTION
def run_ml():
    import mlflow
    import gc
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier as SkRF
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import roc_auc_score, accuracy_score, f1_score
    import joblib

    gc.collect()

    # ── LOAD DATA ──────────────────────────────────────────
    pdf = spark.table("training_project.gold_ml_features").toPandas()

    pdf["label"] = pdf["training_effectiveness"].apply(
        lambda x: 1 if str(x).upper() in ["YES", "HIGH", "EFFECTIVE"] else 0
    )

    pdf = pdf.fillna({
        "age": 30, "experience_years": 2, "duration_days": 5,
        "pre_test_score": 50, "post_test_score": 60,
        "attendance_percentage": 75, "satisfaction_score": 3,
        "score_improvement": 10, "productivity_gain": 5
    })

    le_type = LabelEncoder()
    le_diff = LabelEncoder()
    pdf["training_type"]    = le_type.fit_transform(pdf["training_type"].astype(str))
    pdf["difficulty_level"] = le_diff.fit_transform(pdf["difficulty_level"].astype(str))

    feature_cols = [
        "age", "experience_years", "duration_days",
        "pre_test_score", "post_test_score", "attendance_percentage",
        "satisfaction_score", "score_improvement", "productivity_gain",
        "training_type", "difficulty_level"
    ]

    X = pdf[feature_cols]
    y = pdf["label"]

    # ── BALANCE ────────────────────────────────────────────
    from sklearn.utils import resample
    df_0 = pdf[pdf["label"] == 0]
    df_1 = pdf[pdf["label"] == 1]
    min_count = min(len(df_0), len(df_1))

    # ✅ Skip ML if not enough data
    if min_count < 10:
        print(f"⚠ Not enough data to train (min class size: {min_count}). Skipping ML.")
        print("✅ ML Completed (skipped — insufficient data)")
        return

    df_0 = resample(df_0, n_samples=min_count, random_state=42)
    df_1 = resample(df_1, n_samples=min_count, random_state=42)
    pdf_bal = pd.concat([df_0, df_1])

    X = pdf_bal[feature_cols]
    y = pdf_bal["label"]

    print("Balanced dataset size:", len(pdf_bal))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print("Train:", len(X_train), "| Test:", len(X_test))

    # ── TRAIN SKLEARN MODEL ────────────────────────────────
    sk_model = SkRF(n_estimators=5, max_depth=3, random_state=42)
    sk_model.fit(X_train, y_train)

    y_pred  = sk_model.predict(X_test)
    y_proba = sk_model.predict_proba(X_test)[:, 1]

    auc = roc_auc_score(y_test, y_proba)
    acc = accuracy_score(y_test, y_pred)
    f1  = f1_score(y_test, y_pred)

    print(f"✅ AUC: {auc:.4f} | Accuracy: {acc:.4f} | F1: {f1:.4f}")

    # ── LOG TO MLFLOW (sklearn — no Spark ML cache) ────────
    mlflow.set_experiment("/Shared/training_effectiveness_model")

    from mlflow.models.signature import infer_signature

    with mlflow.start_run(run_name="RandomForest_Sklearn") as run:
        mlflow.log_metrics({"AUC": auc, "Accuracy": acc, "F1": f1})
        signature = infer_signature(X_train, sk_model.predict(X_train))
        mlflow.sklearn.log_model(sk_model, "random_forest_model", signature=signature)
        best_run_id = run.info.run_id

    # ── REGISTER MODEL ─────────────────────────────────────
    model_uri = f"runs:/{best_run_id}/random_forest_model"
    mlflow.register_model(model_uri, "workspace.default.trainingeffectivenessmodel")
    print("✅ Model Registered in MLflow Model Registry")

    # ── SAVE LOCALLY FOR STREAMLIT ─────────────────────────
    joblib.dump(sk_model,        "training_model.pkl")
    joblib.dump(le_type,         "type_encoder.pkl")
    joblib.dump(le_diff,         "difficulty_encoder.pkl")
    joblib.dump(feature_cols,    "feature_order.pkl")

    gc.collect()
    print("✅ ML Completed")


# COMMAND ----------

# DBTITLE 1,MONITORING FUNCTION
def run_monitoring():
    import mlflow
    import mlflow.sklearn
    import gc
    import pandas as pd
    from sklearn.metrics import roc_auc_score
    from mlflow.tracking import MlflowClient
    from pyspark.sql.functions import col, avg, count, when, rand, abs as spark_abs
    from pyspark.sql import Row

    gc.collect()

    # ── LOAD GOLD ML FEATURES ─────────────────────────────
    df = spark.table("training_project.gold_ml_features")
    print("Total Records:", df.count())

    # ── BASELINE STATS ─────────────────────────────────────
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
    baseline_stats.write.format("delta") \
        .mode("overwrite").option("overwriteSchema", "true") \
        .saveAsTable("training_project.model_baseline_stats")
    print("✅ Baseline statistics stored")

    # ── SIMULATE NEW INCOMING DATA (30%) ──────────────────
    new_data = df.orderBy(rand()).limit(int(df.count() * 0.3))
    new_data.write.format("delta") \
        .mode("overwrite").option("overwriteSchema", "true") \
        .saveAsTable("training_project.new_incoming_data")
    print("New incoming data records:", new_data.count())

    # ── DRIFT CHECK ────────────────────────────────────────
    baseline = spark.table("training_project.model_baseline_stats")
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
    drift_check = baseline_renamed.crossJoin(new_stats).select(
        spark_abs(col("base_age")          - col("new_avg_age")).alias("age_diff"),
        spark_abs(col("base_experience")   - col("new_avg_experience")).alias("experience_diff"),
        spark_abs(col("base_improvement")  - col("new_avg_improvement")).alias("improvement_diff"),
    )
    print("📊 Feature Drift Check:")
    drift_check.show()

    # ── LOAD SKLEARN MODEL FROM MLFLOW (no Spark ML cache) ─
    model_name = "workspace.default.trainingeffectivenessmodel"
    client = MlflowClient()
    latest_version = max(
        [int(v.version) for v in client.search_model_versions(f"name='{model_name}'")]
    )
    model_uri = f"models:/{model_name}/{latest_version}"
    print(f"Loading model version: {latest_version}")

    loaded_model = mlflow.sklearn.load_model(model_uri)
    print("✅ Model Loaded Successfully")

    # ── SCORE NEW DATA WITH SKLEARN ────────────────────────
    import joblib
    feature_cols = joblib.load("feature_order.pkl")

    new_pdf = spark.table("training_project.new_incoming_data").toPandas()
    new_pdf["label"] = new_pdf["training_effectiveness"].apply(
        lambda x: 1 if str(x).upper() in ["YES", "HIGH", "EFFECTIVE"] else 0
    )

    le_type = joblib.load("type_encoder.pkl")
    le_diff = joblib.load("difficulty_encoder.pkl")
    new_pdf["training_type"]    = le_type.transform(new_pdf["training_type"].astype(str))
    new_pdf["difficulty_level"] = le_diff.transform(new_pdf["difficulty_level"].astype(str))

    new_pdf = new_pdf.dropna(subset=feature_cols)
    X_new = new_pdf[feature_cols]
    y_new = new_pdf["label"]

    y_proba = loaded_model.predict_proba(X_new)[:, 1]
    new_auc = roc_auc_score(y_new, y_proba)

    # ── BASELINE AUC ──────────────────────────────────────
    try:
        baseline_auc = spark.table("training_project.model_monitoring_results") \
            .select("baseline_auc").first()[0]
    except Exception:
        baseline_auc = new_auc

    drift_threshold  = 0.05
    performance_drop = baseline_auc - new_auc

    print("Baseline AUC      :", baseline_auc)
    print("New AUC           :", new_auc)
    print("Performance Drop  :", performance_drop)

    if performance_drop > drift_threshold:
        print("⚠ ALERT: Model Performance Drift Detected")
    else:
        print("✅ Model Performance Stable")

    monitoring_result = spark.createDataFrame([
        Row(baseline_auc=float(baseline_auc),
            new_auc=float(new_auc),
            performance_drop=float(performance_drop))
    ])
    monitoring_result.write.format("delta") \
        .mode("overwrite").option("overwriteSchema", "true") \
        .saveAsTable("training_project.model_monitoring_results")

    del loaded_model
    gc.collect()
    print("✅ Monitoring Completed")

# COMMAND ----------

# DBTITLE 1,RETRAINING FUNCTION
def run_retraining():
    import mlflow
    import mlflow.sklearn
    import gc
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier as SkRF
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import roc_auc_score
    from sklearn.utils import resample
    import joblib
    from pyspark.sql import Row

    gc.collect()

    # ── READ MONITORING RESULTS ────────────────────────────
    monitor       = spark.table("training_project.model_monitoring_results").collect()[0]
    baseline_auc  = monitor["baseline_auc"]
    new_auc       = monitor["new_auc"]
    performance_drop = monitor["performance_drop"]

    print("Baseline AUC    :", baseline_auc)
    print("New AUC         :", new_auc)
    print("Performance Drop:", performance_drop)

    if performance_drop <= 0.05:
        report = spark.createDataFrame([Row(
            baseline_auc=float(baseline_auc), new_auc=float(new_auc),
            performance_drop=float(performance_drop), retraining_triggered=False
        )])
        report.show()
        print("⛔ Skipping retraining (no drift)")
        print("✅ Retraining Completed")
        return

    print("⚠ Drift Detected — Retraining Required")

    # ── LOAD DATA ──────────────────────────────────────────
    pdf = spark.table("training_project.gold_ml_features").toPandas()
    pdf["label"] = pdf["training_effectiveness"].apply(
        lambda x: 1 if str(x).upper() in ["YES", "HIGH", "EFFECTIVE"] else 0
    )
    pdf = pdf.dropna(subset=["label"])

    feature_cols = joblib.load("feature_order.pkl")
    le_type = joblib.load("type_encoder.pkl")
    le_diff = joblib.load("difficulty_encoder.pkl")

    pdf["training_type"]    = le_type.transform(pdf["training_type"].astype(str))
    pdf["difficulty_level"] = le_diff.transform(pdf["difficulty_level"].astype(str))

    df_0 = pdf[pdf["label"] == 0]
    df_1 = pdf[pdf["label"] == 1]
    min_count = min(len(df_0), len(df_1))

    # ✅ Skip retraining if not enough data
    if min_count < 10:
        print(f"⚠ Not enough data to retrain (min class size: {min_count}). Skipping.")
        print("✅ Retraining Completed (skipped — insufficient data)")
        return

    pdf_bal = pd.concat([
        resample(df_0, n_samples=min_count, random_state=42),
        resample(df_1, n_samples=min_count, random_state=42)
    ])
    X = pdf_bal[feature_cols]
    y = pdf_bal["label"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Dataset Count:", len(pdf_bal))

    sk_model = SkRF(n_estimators=5, max_depth=3, random_state=42)
    sk_model.fit(X_train, y_train)
    auc_score = roc_auc_score(y_test, sk_model.predict_proba(X_test)[:, 1])
    print("✅ New Model AUC:", auc_score)

    mlflow.set_experiment("/Shared/training_effectiveness_model")
    from mlflow.models.signature import infer_signature

    with mlflow.start_run(run_name="Retrained_Model") as run:
        mlflow.log_metric("AUC", auc_score)
        signature = infer_signature(X_train, sk_model.predict(X_train))
        mlflow.sklearn.log_model(sk_model, "retrained_model", signature=signature)
        new_run_id = run.info.run_id

    mlflow.register_model(
        f"runs:/{new_run_id}/retrained_model",
        "workspace.default.trainingeffectivenessmodel"
    )
    print("✅ New Model Version Registered Successfully")

    joblib.dump(sk_model, "training_model.pkl")

    report = spark.createDataFrame([Row(
        baseline_auc=float(baseline_auc), new_auc=float(new_auc),
        performance_drop=float(performance_drop), retraining_triggered=True
    )])
    report.show()

    gc.collect()
    print("✅ Retraining Completed")

# COMMAND ----------

# DBTITLE 1,MASTER PIPELINE
# ============================================================
# 🔥 MASTER PIPELINE
# ============================================================
 
def run_full_pipeline():
 
    print("=" * 60)
    print("🚀 Starting Full Pipeline...")
    print("=" * 60)
 
    run_bronze()
    print()
 
    run_silver()
    print()
 
    run_gold()
    print()
 
    run_ml()
    print()
 
    run_monitoring()
    print()
 
    run_retraining()
    print()
 
    print("=" * 60)
    print("🎉 PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)
 
 

# COMMAND ----------

run_full_pipeline()