# 📂 Data Samples

This folder contains **anonymized sample data** for demonstration and testing purposes only.

> ⚠️ **Note:** These are not real production records.  
> Full dataset contains 10,000 rows per file. Only 15–20 sample rows are committed here for portfolio demonstration.  
> All employee names and IDs are from synthetic/generated data.

---

## 📄 Files

| File | Description | Rows |
|------|-------------|------|
| `Training_Performance_Feedback.csv` | Employee pre/post training performance metrics, satisfaction scores, and feedback comments | ~15 rows |
| `Training_Programs.csv` | Training program catalog with trainer details, duration, type, and difficulty level | ~15 rows |
| `User_Training_Registration.csv` | Employee registration records with demographics, department, role, and assigned training | ~15 rows |

---

## 🗂️ Schema Reference

### `Training_Performance_Feedback.csv`

| Column | Type | Description |
|--------|------|-------------|
| `performance_id` | float | Unique performance record identifier |
| `employee_id` | string | Employee identifier (e.g. EMP7402) |
| `training_id` | string | Linked training program ID |
| `pre_test_score` | float | Assessment score before training |
| `skill_level_before` | string | Skill level before (BEGINNER / INTERMEDIATE / ADVANCED) |
| `confidence_level_before` | float | Confidence rating before training (1–5) |
| `post_test_score` | float | Assessment score after training |
| `skill_level_after` | string | Skill level after training |
| `confidence_level_after` | float | Confidence rating after training (1–5) |
| `attendance_percentage` | float | Training attendance % |
| `completion_status` | string | COMPLETED / IN PROGRESS / DROPPED |
| `tasks_completed_before` | float | Tasks completed before training |
| `tasks_completed_after` | float | Tasks completed after training |
| `avg_task_time_before` | float | Average task time before (hours) |
| `avg_task_time_after` | float | Average task time after (hours) |
| `quality_score_before` | float | Work quality score before training |
| `quality_score_after` | float | Work quality score after training |
| `error_rate_before` | float | Error rate before training |
| `error_rate_after` | float | Error rate after training |
| `project_complexity_before` | string | Project complexity before (LOW / MEDIUM / HIGH) |
| `project_complexity_after` | string | Project complexity after |
| `satisfaction_score` | float | Employee satisfaction rating (1–5) |
| `feedback_comments` | string | Free-text feedback comment |
| `training_effectiveness` | string | Target label — YES / NO |
| `assessment_date` | date | Date of assessment |
| `feedback_date` | date | Date feedback was submitted |

---

### `Training_Programs.csv`

| Column | Type | Description |
|--------|------|-------------|
| `training_id` | string | Unique training program ID (e.g. TR07402) |
| `training_name` | string | Name of the training program |
| `training_type` | string | TECHNICAL / SOFT SKILLS / LEADERSHIP |
| `difficulty_level` | string | BEGINNER / INTERMEDIATE / ADVANCED |
| `duration_days` | float | Duration of the program in days |
| `trainer_name` | string | Assigned trainer name |
| `start_date` | date | Training start date |
| `end_date` | date | Training end date |

---

### `User_Training_Registration.csv`

| Column | Type | Description |
|--------|------|-------------|
| `record_id` | float | Unique registration record ID |
| `employee_id` | string | Employee identifier (e.g. EMP7402) |
| `name` | string | Employee name (synthetic) |
| `age` | float | Employee age |
| `gender` | string | Gender |
| `education_level` | string | BCA / BE / MCA / MBA etc. |
| `specialization` | string | Academic specialization (CS / ECE etc.) |
| `user_type` | string | FRESHER / EMPLOYEE / INTERN |
| `college_name` | string | College attended |
| `joining_date` | date | Company joining date |
| `experience_years` | float | Years of experience |
| `department` | string | Department (IT / HR / Support etc.) |
| `role` | string | Job role (Developer / Tester etc.) |
| `training_id` | string | Linked training program ID |
| `registration_date` | date | Date of training registration |

---

## 🔗 How the 3 Files Link Together

```
User_Training_Registration.csv
        employee_id ──────────────────────────────┐
        training_id ──────┐                       │
                          ↓                       ↓
              Training_Programs.csv    Training_Performance_Feedback.csv
              (program details)        (pre/post scores, satisfaction)
```

---

## 🔄 How This Data Flows in the Platform

```
Training_Programs.csv  +  User_Training_Registration.csv
                    ↓
        Databricks Volume (new_data/)
                    ↓
        Bronze Layer (raw ingestion via PySpark)
                    ↓
        Silver Layer (cleaned, deduplicated, standardized)
                    ↓
        Gold Layer (aggregated KPIs, effectiveness scores)
                    ↓
        Analytics Dashboard + ML Model

Training_Performance_Feedback.csv
                    ↓
        silver_feedback (Delta Table)
                    ↓
        Feedback Intelligence Page + ML Prediction + ML Monitoring
```

---

## 🚫 What Is NOT Included Here

| Excluded | Reason |
|----------|--------|
| Full 10,000-row production CSVs | Too large for GitHub; sample rows sufficient for demo |
| `.pkl` model files | Reproducible via ML notebook in `notebooks/ml/` |
| Parquet / Delta files | Databricks-managed; not portable |
| Real access tokens or secrets | Stored in Databricks Secrets + Streamlit `secrets.toml` |

---

## ▶️ To Use These Samples

1. Go to the running Streamlit app
2. Navigate to **Admin Panel → Data Upload & Pipeline Control → Upload Data tab**
3. Upload any of the 3 CSV files using the file uploader
4. Click **Confirm Upload** — file lands in Databricks Volume (`new_data/`)
5. Go to **Pipeline Control tab** → Click **Run Pipeline**
6. Bronze → Silver → Gold layers process automatically
7. Dashboard data refreshes automatically

---

*Part of the IT Training Analytics & Feedback Intelligence Platform — MCA Major Project 2026*
