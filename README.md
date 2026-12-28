# 🎓 Campus Chanakya 
### Intelligent Campus Management System | ML • Deep Learning • GenAI

Campus Chanakya is an AI-powered college management and student engagement platform designed to bring academic management, campus communication, student analytics and intelligent recommendations into a single ecosystem.

The upgraded vision of Campus Chanakya  combines **Machine Learning, Deep Learning, Natural Language Processing and Generative AI** to transform traditional college ERP systems into intelligent, data-driven platforms.

---

## 🚀 Project Vision

Traditional college ERP systems primarily store and display student information. Campus Chanakya aims to go beyond that by using AI/ML to generate meaningful insights, predict academic outcomes and personalize the student experience.

The platform focuses on:

- Intelligent academic performance prediction.
- Student academic risk analysis.
- Deep learning-based document classification.
- Personalized course and club recommendations.
- AI-powered campus announcements.
- Intelligent student community moderation.
- Automated academic and administrative workflows.

---

## ✨ Core Features

### 1. Unified Smart Dashboard
- Centralized student dashboard.
- CPI, attendance and academic performance overview.
- Recent assignments and announcements.
- Daily class schedules and classroom information.

### 2. Smart Announcements (OCR + GenAI)
- Upload academic notices in image or PDF format.
- Extract text using EasyOCR.
- Generate AI-powered summaries and titles.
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
- Calculate the classes required to reach a target attendance percentage.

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

# 🧠 Machine Learning & Deep Learning (Campus Chanakya 2.0)

The next development phase introduces dedicated ML/DL modules to make the platform predictive, personalized and intelligent.

### 1. Student Academic Performance Prediction
**Approach:** Supervised Machine Learning

Predict expected academic performance using:
- Previous semester SGPA/CGPA.
- Attendance records.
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
**Approach:** Classification

Identify students who may require additional academic support based on attendance, examination performance and assignment trends.

**Models:**
- Logistic Regression
- Random Forest Classifier
- XGBoost Classifier

### 3. Deep Learning-Based Notice Classification
**Approach:** NLP + Deep Learning

Automatically classify extracted announcement text into categories such as:
- Examination
- Placement
- Internship
- Scholarship
- Events
- Academic deadlines
- Administration

**Models:**
- TF-IDF + SVM (baseline)
- LSTM / BiLSTM
- DistilBERT
- BERT

### 4. Personalized Student Recommendation System
**Approach:** Recommendation Systems

Recommend relevant:
- Technical clubs.
- Workshops and events.
- Courses and learning resources.
- Internship opportunities.

**Techniques:**
- Content-Based Filtering.
- Collaborative Filtering.
- Hybrid Recommendation Systems.

### 5. Deep Learning-Based Community Moderation
**Approach:** NLP + Transformers

Develop a trained model to identify inappropriate content and improve student community safety.

**Models:**
- BiLSTM
- DistilBERT

**Classification categories:**
- Toxic content.
- Harassment.
- Hate speech.
- Offensive language.
- Threatening content.

### 6. Intelligent Timetable Optimization
**Approach:** Optimization Algorithms

Generate optimized academic schedules considering:
- Faculty availability.
- Classroom availability.
- Laboratory requirements.
- Batch schedules.
- Scheduling conflicts.

**Algorithms:**
- Genetic Algorithms.
- Simulated Annealing.
- Constraint-Based Optimization.

---

## 🛠️ Technology Stack

### Backend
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

### Frontend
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
                  STUDENT / FACULTY
                          |
                          v
                    FRONTEND
                          |
                          v
                   FASTAPI BACKEND
                          |
           +--------------+--------------+
           |              |              |
           v              v              v
       DATABASE       ERP MODULES     ML/DL SERVICE
           |              |              |
           |         +----+----+         |
           |         |         |         |
           |      Attendance Results  Academic ML
           |      Notices    Assignments
           |                            NLP Models
           |                            Recommendation
           |                            Moderation
           |                                |
           +--------------------------------+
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

*The structure above represents the proposed organization for Campus Chanakya 2.0; adapt it to the actual repository as modules are developed.*

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10+
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Aayansh207/Campus-Chanakya.git

cd Campus-Chanakya
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Create a `.env` file and configure the required credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///./campus_chanakya.db
```

### 5. Start the backend

Use the actual FastAPI application entry point:

```bash
uvicorn app.main:app --reload
```

### 6. Access API documentation

```text
http://127.0.0.1:8000/docs
```

---

## 🔮 Future Scope

- AI-powered academic assistant.
- Intelligent timetable optimization.
- Advanced student performance analytics.
- Personalized placement preparation recommendations.
- Alumni networking and mentorship.
- Voice-based campus assistant.
- Advanced agentic AI workflows.
- Integration with institutional ERP systems.

---

## 🔐 Data Privacy & Responsible AI

- Protect student information using secure authentication.
- Use authorized and anonymized academic datasets for model development.
- Keep predictive insights advisory rather than using them as automatic decisions.
- Evaluate models for bias and reliability.
- Protect API credentials and sensitive information through environment variables.

---

## 🎯 Project Objective

Campus Chanakya aims to create a unified intelligent campus ecosystem where students, faculty and administrators can interact with academic information through predictive analytics, intelligent automation and personalized AI-driven experiences.

**From managing campus activities to understanding student needs — Campus Chanakya brings intelligence to campus life.**

---

⭐ If you find this project interesting, consider starring the repository!
