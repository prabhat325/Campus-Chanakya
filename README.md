# 🎓 Campus Chanakya
### Intelligent Campus Management System | Machine Learning • Deep Learning • GenAI

[![Campus Chanakya CI](https://github.com/prabhat325/Campus-Chanakya/actions/workflows/ci.yml/badge.svg)](https://github.com/prabhat325/Campus-Chanakya/actions/workflows/ci.yml)

> **Model Benchmarks & Guardrails:** See [docs/MODEL_CARDS.md](docs/MODEL_CARDS.md) for observed evaluation metrics across SGPA regression, Academic Risk, Notice Classification, and Community Moderation.

Campus Chanakya is an intelligent, AI-powered campus management platform designed to bring academic management, student engagement, campus communication and personalized learning into a unified ecosystem.

The platform integrates **Machine Learning, Deep Learning, Natural Language Processing and Generative AI** to move beyond traditional college ERP systems by providing predictive academic insights, intelligent automation, personalized recommendations and data-driven decision-making.

---

## 🚀 Vision

Traditional college management systems primarily focus on storing and displaying information. Campus Chanakya aims to make this information intelligent and actionable.

By combining academic data, student interactions and AI-powered systems, the platform aims to:

- Predict student academic performance.
- Identify students who may need academic assistance.
- Automate campus notice processing and classification.
- Provide personalized learning and club recommendations.
- Improve student community safety through intelligent moderation.
- Optimize academic scheduling.
- Simplify communication between students, faculty and administration.

---

## ✨ Key Features

### 1. Unified Smart Dashboard
- Centralized student dashboard.
- CPI, attendance and academic performance overview.
- Recent assignments and announcements.
- Daily class schedules and classroom information.

### 2. Smart Announcements (OCR + GenAI)
- Upload academic notices in image or PDF format.
- Extract text using EasyOCR.
- Generate AI-powered summaries and titles using Google Gemini.
- Automatically categorize announcements.
- Highlight important deadlines and information.

### 3. Dynamic Timetable
- Weekly class timetable.
- Color-coded lectures, laboratories and breaks.
- Classroom and schedule information.

### 4. Attendance & Bunk Advisor
- Subject-wise attendance tracking.
- Present, absent and total class statistics.
- Calculate permissible bunk opportunities while maintaining attendance requirements.
- Calculate the number of classes required to reach a target attendance percentage.

### 5. AI-Assisted Assignment Management
- Assignment deadline tracking.
- Due soon, overdue and submitted filters.
- Assignment document access.
- Academic task management.

### 6. Clubs & Committees
- Explore college clubs and committees.
- Technical, cultural and sports categories.
- Club descriptions and interest-based discovery.

### 7. Examination Results & Analytics
- Semester-wise academic results.
- SGPA and CGPA tracking.
- Subject-wise marks and grades.
- Transcript generation and PDF export.

### 8. Clean Feed – Student Community
- Anonymous student discussions.
- Upvote and downvote functionality.
- AI-powered post categorization.
- Toxicity and inappropriate content moderation.

---

# 🧠 Machine Learning & Deep Learning Modules

Campus Chanakya incorporates dedicated ML and DL systems to make campus management predictive, personalized and intelligent.

### 1. Student Academic Performance Prediction
**Domain:** Supervised Machine Learning

Predict expected academic performance using:
- Previous semester SGPA and CGPA.
- Subject-wise attendance.
- Internal examination marks.
- Assignment submission history.
- Historical academic performance.

**Models:**
- Linear Regression
- Random Forest Regressor
- XGBoost Regressor

**Explainability:**
- SHAP-based feature importance.
- Identification of factors influencing predictions.

### 2. Student Academic Risk Prediction
**Domain:** Classification & Predictive Analytics

Identify students who may require additional academic support based on academic and engagement patterns.

**Input Features:**
- Attendance trends.
- Internal examination performance.
- Assignment submission history.
- Semester-wise performance changes.

**Models:**
- Logistic Regression
- Random Forest Classifier
- XGBoost Classifier

### 3. Deep Learning-Based Notice Classification
**Domain:** NLP & Deep Learning

Automatically classify extracted announcement text into categories such as:
- Examination
- Placement
- Internship
- Scholarship
- Events
- Academic Deadlines
- Administration

**Models:**
- TF-IDF + SVM (Baseline)
- LSTM / BiLSTM
- DistilBERT
- BERT

Additional capabilities:
- Important information extraction.
- Deadline identification.
- Duplicate notice detection.
- Urgency classification.

### 4. Personalized Student Recommendation System
**Domain:** Recommendation Systems

Provide personalized recommendations based on student interests, preferences and interaction history.

**Recommendations:**
- Technical clubs.
- Workshops and events.
- Courses and learning resources.
- Internship opportunities.

**Techniques:**
- Content-Based Filtering.
- Collaborative Filtering.
- Hybrid Recommendation Systems.

### 5. Deep Learning-Based Community Moderation
**Domain:** NLP & Transformers

Develop trained deep learning models to identify inappropriate content and improve student community safety.

**Models:**
- BiLSTM
- DistilBERT

**Classification Categories:**
- Toxic Content.
- Harassment.
- Hate Speech.
- Offensive Language.
- Threatening Content.

### 6. Intelligent Timetable Optimization
**Domain:** Artificial Intelligence & Optimization

Generate optimized academic schedules while considering:
- Faculty availability.
- Classroom availability.
- Laboratory requirements.
- Student batch schedules.
- Scheduling conflicts.

**Algorithms:**
- Genetic Algorithms.
- Simulated Annealing.
- Constraint-Based Optimization.

---

## 🛠️ Technology Stack

### Backend Development
- Python
- FastAPI
- SQLite3
- JWT Authentication
- Argon2 Password Hashing
- FastAPI BackgroundTasks

### Machine Learning
- Scikit-learn
- XGBoost
- Pandas
- NumPy
- SHAP

### Deep Learning & NLP
- PyTorch
- Hugging Face Transformers
- LSTM / BiLSTM
- BERT / DistilBERT

### Generative AI & Document Processing
- Google Gemini API
- EasyOCR
- pdf2image
- pypdf

### Frontend Development
- HTML5
- CSS3
- JavaScript

### Deployment & MLOps
- Docker
- MLflow
- FastAPI Model Serving

---

## 🏗️ System Architecture

```text
                 STUDENTS / FACULTY / ADMIN
                            |
                            v
                        FRONTEND
                            |
                            v
                      FASTAPI BACKEND
                            |
          +-----------------+-----------------+
          |                 |                 |
          v                 v                 v
       DATABASE         ERP MODULES       ML/DL SERVICE
          |                 |                 |
          |            +----+----+       +----+------+
          |            |         |       |           |
          |        Attendance  Results  ML Models   DL Models
          |        Notices     Assignments
          |                              |
          |                       Recommendations
          |                       NLP Classification
          |                       Academic Prediction
          |                       Content Moderation
          |                              |
          +------------------------------+
                            |
                            v
                    INTELLIGENT INSIGHTS
                            |
                            v
                      USER DASHBOARD
```

---

## 📂 Project Structure

```text
Campus-Chanakya/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── database/
│   └── requirements.txt
│
├── frontend/
│   ├── assets/
│   ├── css/
│   ├── js/
│   └── pages/
│
├── ml/
│   ├── academic_prediction/
│   ├── academic_risk/
│   ├── recommendation/
│   └── evaluation/
│
├── deep_learning/
│   ├── notice_classification/
│   ├── community_moderation/
│   └── models/
│
├── docs/
├── tests/
├── .env.example
├── .gitignore
└── README.md
```

*The directory structure represents the proposed project organization and can be adapted as development progresses.*

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.11+
- Node.js 20+ and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/prabhat325/Campus-Chanakya.git
cd Campus-Chanakya
```

### 2. Backend Setup & Seed

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env  # set a strong SECRET_KEY
python -m backend.database.seed
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Frontend Setup (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

### 4. Train ML / DL Models

```bash
python -m ml.academic_prediction.train
python -m ml.academic_risk.train
python -m deep_learning.notice_classification.train
python -m deep_learning.community_moderation.train
```

### 5. Run Tests & Docker

```bash
pytest tests/ -v
docker compose up --build
```

### 6. Access API Documentation

```text
http://127.0.0.1:8000/docs
```

---

## 🔮 Future Scope

- AI-powered academic assistant.
- Advanced academic performance analytics.
- Intelligent timetable optimization.
- Personalized placement preparation recommendations.
- Alumni networking and mentorship.
- Voice-based campus assistant.
- Advanced agentic AI workflows.
- Integration with institutional ERP systems.
- Advanced student engagement analytics.

---

## 🔐 Data Privacy & Responsible AI

- Secure authentication and authorization.
- Protection of student academic information.
- Use of authorized and anonymized datasets for model training.
- Explainable and responsible predictive analytics.
- Secure storage of API credentials and sensitive information.
- Human oversight for consequential academic decisions.

---

## 🎯 Objective

Campus Chanakya aims to build a unified intelligent campus ecosystem where students, faculty and administrators can interact with academic information through predictive analytics, intelligent automation and personalized AI-driven experiences.

**Making campus management smarter, academic insights more meaningful and student experiences more intelligent.**

---

## 👨‍💻 Repository

**GitHub:** [Campus-Chanakya](https://github.com/prabhat325/Campus-Chanakya)

⭐ If you find this project interesting, consider starring the repository!
