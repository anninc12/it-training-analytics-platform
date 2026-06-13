# 🎓 IT Training Analytics & Feedback Intelligence Platform

> **End-to-End Data Engineering, Analytics, ML Monitoring and AI Assistant Platform**  
> Built using Databricks · PySpark · Delta Lake · MLflow · Streamlit · Groq LLM

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Databricks](https://img.shields.io/badge/Databricks-Free%20Tier-orange?style=flat-square&logo=databricks)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![MLflow](https://img.shields.io/badge/MLflow-Tracking-blue?style=flat-square&logo=mlflow)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Medallion%20Architecture-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

---

## 📌 Project Overview

The **IT Training Analytics & Feedback Intelligence Platform** is a full-stack data engineering and machine learning platform that enables L&D (Learning & Development) teams to:

- Track employee training registrations and completion rates in real time
- Analyze trainer performance and skill improvement trends across departments
- Predict training effectiveness using a machine learning model
- Monitor ML model drift and trigger automated retraining pipelines
- Interact with live Databricks data using a natural language AI assistant
- Manage users, access requests, and data pipelines from an admin control center

This project demonstrates a complete **data engineering + MLOps + AI** workflow from raw CSV ingestion to a production-grade Streamlit application.

---

## 🏗️ Architecture

```
Raw CSV Files (Training Data + Feedback)
            ↓
    Databricks Volume (Landing Zone)
            ↓
    ┌───────────────────┐
    │   Bronze Layer    │  ← Raw ingestion via PySpark
    │  (Delta Tables)   │
    └────────┬──────────┘
             ↓
    ┌───────────────────┐
    │   Silver Layer    │  ← Cleaning, deduplication, standardization
    │  (Delta Tables)   │
    └────────┬──────────┘
             ↓
    ┌───────────────────┐
    │    Gold Layer     │  ← Aggregated KPIs, trainer performance, effectiveness scores
    │  (Delta Tables)   │
    └────────┬──────────┘
             ↓
    ┌────────────────────────────────────────────┐
    │            Streamlit Application           │
    │                                            │
    │  Analytics Dashboard  │  ML Prediction     │
    │  ML Monitoring        │  AI Assistant      │
    │  Admin Panel          │  Feedback Intel    │
    └────────────────────────────────────────────┘
             ↓
    ┌───────────────────┐
    │   MLflow Registry │  ← Model versioning, AUC tracking, drift detection
    └───────────────────┘
```

> 📸 See `docs/architecture.png` for the full visual diagram.

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Storage | Databricks Delta Lake (Free Tier) |
| Data Processing | Apache PySpark |
| Orchestration | Databricks Jobs API |
| ML Framework | Scikit-learn (Random Forest), MLflow |
| AI Assistant | Groq LLM (LLaMA 3) + Databricks SQL |
| Frontend | Streamlit |
| Authentication | Role-based (Admin / User) with Delta Table |
| Deployment | Streamlit Community Cloud |
| Data Format | Delta Tables, Databricks Volumes (CSV) |

---

## ✨ Features

### 🔐 Login & Access Control
- Role-based authentication (Admin / User)
- New user registration with admin approval workflow
- Account activation with auto-generated Employee ID
- Registration status check tab
- Notifications system via Delta Table

### 🏠 Home Dashboard
- Live KPI cards (total employees, active trainings, avg satisfaction, completion rate)
- System architecture overview panel
- Real-time training activity feed (UNION of historical + live registration data)

### 📊 Analytics Dashboard (5 Tabs)
- **Training Performance** — ranked leaderboard by effectiveness score
- **Completion Rates** — donut chart by program with drill-down
- **Trainer Analysis** — trainer-wise performance comparison
- **Skill Improvement** — distribution across departments
- **AI Chart Explanations** — Groq LLM explains each chart in plain English

### 🤖 ML Prediction
- Random Forest Classifier trained on 11 features
- Real-time prediction with confidence score
- Feature importance bar chart
- What-if simulation engine (adjust inputs, see prediction change)
- Prediction history logging with CSV export

### 📡 ML Monitoring Console
- AUC baseline vs current tracking
- Feature drift detection across 7 key features
- Root cause analysis table
- Data quality scoring
- Concept drift gauge
- Automated decision engine (Retrain / Monitor / Stable verdict)
- Model version comparison
- Retraining control panel with MLflow integration

### 🧠 AI Assistant
- Groq LLM (LLaMA 3) powered chatbot
- Natural language → SQL → Databricks query → Plain English answer pipeline
- Text-to-Speech (TTS) audio output
- Chat history persistence within session

### ⚙️ Admin Panel
- User approval / rejection workflow with instant notification
- User activity monitor (registrations, enrollments, feedback feed)
- Feedback KPIs (avg satisfaction, positive %, negative %)
- Bronze / Silver / Gold table record counts and data freshness
- ML model registry + drift alert panel
- CSV upload to Databricks Volume
- Pipeline trigger via Databricks Jobs API

### 🧠 Feedback Intelligence
- Dual-source feedback explorer (historical + live Delta data)
- Smart filters (department, program, trainer, date range)
- AI insight alerts
- Root cause analysis tables
- ML impact explainer
- High-risk training detection

### 👤 User Panel
- Personal training catalog with search and type filters
- Training registration form (role-based: Intern / Fresher / Employee)
- Trainer auto-fetch from Databricks
- Star-rating feedback submission with skill improvement slider
- Real-time status checks

---

## 🗂️ Data Pipeline

```
1. Admin uploads CSV → Databricks Volume (landing zone)
2. Pipeline triggered via Databricks Jobs API
3. Bronze Layer: raw ingestion with PySpark, adds ingestion_time
4. Silver Layer: deduplication, null handling, standardization, employee_id normalization
5. Gold Layer: aggregated training effectiveness scores, trainer KPIs, skill improvement summaries
6. Streamlit app reads from Gold + Silver Delta tables via Databricks SQL connector
7. User activity (registrations, feedback) writes back directly to Silver Delta tables
```

---

## 🤖 Machine Learning Pipeline

```
Training Data (Silver Layer)
        ↓
Feature Engineering (11 features)
        ↓
Random Forest Classifier (Scikit-learn)
        ↓
MLflow Experiment Tracking
        ↓
Model Registry (trainingeffectivenessmodel)
        ↓
Live Predictions (Streamlit ML Prediction Page)
        ↓
Monitoring (AUC tracking, drift detection)
        ↓
Automated Retraining (triggered from Admin Panel)
```

**Model Features:**
`department`, `training_type`, `trainer_name`, `score`, `completion_status`, `satisfaction_score`, `skill_improvement`, `feedback_count`, `avg_trainer_score`, `training_duration_days`, `role_level`

**Target:** `training_effective` (1 = Effective, 0 = Not Effective)

---

## 📸 Screenshots

| Page | Preview |
|------|---------|
| Login | `docs/screenshots/login.png` |
| Home Dashboard | `docs/screenshots/home.png` |
| Analytics Dashboard | `docs/screenshots/analytics.png` |
| ML Prediction | `docs/screenshots/ml_prediction.png` |
| ML Monitoring | `docs/screenshots/ml_monitoring.png` |
| AI Assistant | `docs/screenshots/ai_assistant.png` |
| Admin Panel | `docs/screenshots/admin_panel.png` |
| Feedback Intelligence | `docs/screenshots/feedback_intelligence.png` |

---

## 📁 Project Structure

```
it-training-analytics-platform/
│
├── app/
│   ├── app.py                        # Main Streamlit entry point
│   ├── pages/
│   │   ├── home.py
│   │   ├── analytics_dashboard.py
│   │   ├── ml_prediction.py
│   │   ├── ml_monitoring.py
│   │   ├── ai_assistant.py
│   │   ├── admin_panel.py
│   │   ├── feedback_intelligence.py
│   │   └── user_panel.py
│   ├── models/
│   │   └── (ML model utilities)
│   ├── .streamlit/
│   │   └── secrets.toml              # ← NOT committed (in .gitignore)
│   ├── requirements.txt
│   └── app.yaml
│
├── notebooks/
│   ├── bronze/
│   │   └── Bronze_Layer.py
│   ├── silver/
│   │   └── Silver_Layer.py
│   ├── gold/
│   │   └── Gold_Layer.py
│   ├── ml/
│   │   ├── ML_Model.py
│   │   ├── Model_Monitoring_and_Drift.py
│   │   └── Automated_Model_Retraining.py
│   └── pipeline/
│       ├── pipeline_runner.py
│       └── Creating_Schema.py
│
├── data_samples/
│   ├── sample_feedback.csv
│   ├── sample_training_data.csv
│   └── README.md
│
├── docs/
│   ├── architecture.png
│   └── screenshots/
│
├── README.md
├── LICENSE
└── .gitignore
```

---

## ▶️ How To Run

### Prerequisites
- Python 3.10+
- Databricks Free Tier account
- Groq API key (free at [console.groq.com](https://console.groq.com))
- Streamlit Community Cloud account (for deployment)

### 1. Clone the repository
```bash
git clone https://github.com/anninc12/it-training-analytics-platform.git
cd it-training-analytics-platform
```

### 2. Install dependencies
```bash
pip install -r app/requirements.txt
```

### 3. Configure secrets
Create `app/.streamlit/secrets.toml`:
```toml
DATABRICKS_SERVER_HOSTNAME = "your-databricks-host"
DATABRICKS_TOKEN = "your-databricks-token"
DATABRICKS_HTTP_PATH = "your-http-path"
GROQ_API_KEY = "your-groq-api-key"
```

### 4. Set up Databricks
- Run `notebooks/pipeline/Creating_Schema.py` to create Delta tables
- Upload sample CSVs from `data_samples/` via Admin Panel
- Run the pipeline notebooks in order: Bronze → Silver → Gold → ML

### 5. Run locally
```bash
cd app
streamlit run app.py
```

---

## 📝 Portfolio Notes

> These notes are included for transparency when reviewing this as a portfolio project.

- **SQL Queries:** Some queries use f-string interpolation for simplicity. Parameterized queries are recommended for production deployments.
- **AI Insights Cards:** The Analytics Dashboard insight cards are pre-generated for demo purposes. Dynamic LLM-based generation is the production approach.
- **ML Model:** Trained on synthetic/sample data. Real-world performance would vary with production data volume.
- **Secrets:** All credentials are stored in Databricks Secrets and Streamlit `secrets.toml` — never committed to this repository.

---

## 🚀 Future Improvements

- [ ] Replace f-string SQL with fully parameterized queries
- [ ] Add CI/CD pipeline (GitHub Actions) for automated notebook testing
- [ ] Implement real-time streaming ingestion using Databricks Structured Streaming
- [ ] Add email notification system for admin approvals
- [ ] Expand AI Assistant to support multi-turn conversation memory
- [ ] Add role-based access control at the page level using Streamlit auth
- [ ] Deploy ML model as a REST API endpoint via Databricks Model Serving

---

## 👩‍💻 Author

**Annin C**  
MCA Final Year — Major Project 2026  
[LinkedIn](www.linkedin.com/in/annin2004) · [GitHub](https://github.com/anninc12)

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
